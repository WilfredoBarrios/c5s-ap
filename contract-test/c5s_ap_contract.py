"""C5S-AP 1.0 generic contract test (section 12 of the specification). Nothing here belongs to one application.

Use it from a test of any application::

    from c5s_ap_contract import Contract, subprocess_runner
    contract = Contract(subprocess_runner(["my-advisor.exe"]))
    report = contract.run_all(items=["some.item", "other.item"])
    assert not report["problems"], report["problems"]

A runner is any function ``runner(argv, env=None) -> (exit_code, stdout)``. ``stdout`` is bytes (the real output
bytes, so the ASCII check is exact) or text. ``env`` maps variable names to values, or to None to remove them.
Missing languages must come with ``C5S-LANG-002``, and ``ask_user`` must carry ``answer`` (schema). If ``hello``
reports ``ui_lang`` (the optional ``--ui-lang`` of section 8), ``user_terms.lang`` must follow the interface language:
the ``--ui-lang`` of the call, else the one ``hello`` read from the application's settings (or ``C5S-LANG-003``).
``subprocess_runner`` runs the advisor as a separate process; ``inprocess_runner`` runs ``main(argv, environ)`` in
the same process and also fails a command that touches the network or standard input.

``run_all`` reads the level that ``hello`` declares and runs the checks of that level: Core checks always; at Full,
also "everything valid builds" with the card drafts, the writing rules and the seeded draft. ``run(cases)`` checks a
list of commands of your own. Checks of a SHOULD go to ``report["warnings"]``; of a MUST, to ``report["problems"]``.

Standard library only; it validates against ``schemas/1.0`` of this repository. License: MIT.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_SCHEMAS = Path(__file__).resolve().parent.parent / "schemas" / "1.0"
NEEDS_DRAFT = {"try", "validate", "build", "sample", "preview"}
MAX_BYTES = 8192
SECRET = "C5S-CANARY-7f3a91e0-do-not-repeat"


def _load_checker(folder: Path):
    spec = importlib.util.spec_from_file_location("c5s_ap_check_schemas", folder / "check_schemas.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def subprocess_runner(prefix: list, timeout: float = 120, cwd=None):
    """Runs ``prefix + argv`` as a separate process, with standard input closed (nothing interactive)."""
    def run(argv, env=None):
        environ = dict(os.environ)
        for key, value in (env or {}).items():
            if value is None:
                environ.pop(key, None)
            else:
                environ[key] = value
        done = subprocess.run(list(prefix) + list(argv), capture_output=True, stdin=subprocess.DEVNULL,
                              timeout=timeout, env=environ, cwd=cwd)
        return done.returncode, done.stdout
    return run


class NetworkUsed(RuntimeError):
    pass


@contextlib.contextmanager
def no_network_no_stdin():
    """While a command runs, opening a network connection or reading standard input is a failure."""
    def refuse(*_args, **_kwargs):
        raise NetworkUsed("the command tried to use the network")
    saved = (socket.socket.connect, socket.create_connection, sys.stdin)
    socket.socket.connect = refuse
    socket.create_connection = refuse

    class _Closed(io.StringIO):
        def read(self, *_a):
            raise RuntimeError("the command tried to read standard input")
        readline = read
    sys.stdin = _Closed()
    try:
        yield
    finally:
        socket.socket.connect, socket.create_connection, sys.stdin = saved


def inprocess_runner(main):
    """``main(argv, environ) -> exit code`` writing to ``sys.stdout``; it runs without network or standard input."""
    def run(argv, env=None):
        environ = {k: v for k, v in {**os.environ, **(env or {})}.items() if v is not None}
        out = io.StringIO()
        with no_network_no_stdin(), contextlib.redirect_stdout(out):
            code = main(list(argv), environ)
        return code, out.getvalue()
    return run


def _strip(env):
    return {k: v for k, v in env.items() if k != "elapsed_ms"} if isinstance(env, dict) else env


class Contract:
    def __init__(self, runner, schemas_dir=DEFAULT_SCHEMAS, user_lang: str = "es", max_ms: int = 300,
                 timing_runs: int = 20):
        self.runner, self.user_lang, self.max_ms, self.timing_runs = runner, user_lang, max_ms, timing_runs
        self.checker = _load_checker(Path(schemas_dir))
        self.schemas = self.checker.load_schemas(schemas_dir)
        self.draft_version = None
        self.ui_default = None          # the interface language hello read from the app settings (section 8)
        self.report = {"cases": 0, "problems": [], "warnings": [], "max_bytes": 0, "p95_ms": {}}

    # ── one call ──
    def call(self, argv, env=None, expect_draft_path=False):
        """Runs one command, checks its answer and returns the envelope (or None)."""
        argv = list(argv)
        where = " ".join(argv) or "(no arguments)"

        def bad(text):
            self.report["problems"].append(f"{where}: {text}")
        try:
            code, raw = self.runner(argv, env)
        except Exception as exc:                        # noqa: BLE001 - the test reports, it does not crash
            bad(f"the command raised {type(exc).__name__}: {exc}")
            return None
        self.report["cases"] += 1
        data = raw if isinstance(raw, bytes) else raw.encode("utf-8")
        self.report["max_bytes"] = max(self.report["max_bytes"], len(data))
        if not data.isascii():
            bad("the output has bytes outside ASCII (section 3.3)")
        if data.startswith(b"\xef\xbb\xbf"):
            bad("the output starts with a BOM")
        lines = [line for line in data.splitlines() if line.strip()]
        if len(lines) != 1:
            bad(f"stdout must be exactly one JSON object on one line, got {len(lines)} lines")
            if not lines:
                return None
        try:
            env_ = json.loads(data.decode("utf-8", "replace"))
        except ValueError as exc:
            bad(f"stdout is not JSON ({exc})")
            return None
        errors = self.checker.validate(env_, self.schemas["envelope.json"], self.schemas, "envelope.json")
        for problem in errors:
            bad(f"schema: {problem}")
        if errors or not isinstance(env_, dict):
            return env_ if isinstance(env_, dict) else None
        self._consistency(env_, code, argv, bad, expect_draft_path)
        if len(data) > MAX_BYTES and not ((env_.get("data") or {}).get("page") or {}).get("truncated"):
            self.report["warnings"].append(f"{where}: {len(data)} bytes (SHOULD be at most {MAX_BYTES}; page it)")
        return env_

    def _consistency(self, env_, code, argv, bad, expect_draft_path):
        err = env_["error"]
        if env_["ok"]:
            if code != 0:
                bad(f"ok is true but the exit code is {code}")
        else:
            if code != err["exit_code"]:
                bad(f"the process exit code {code} differs from error.exit_code {err['exit_code']}")
            first = next((d for d in env_["diagnostics"] if d["severity"] == "error"), {})
            for key in ("code", "message", "suggestion", "path", "related"):
                if (first.get(key) or None) != (err.get(key) or None):
                    bad(f"error.{key} is not the same as in the first error of diagnostics")
            if expect_draft_path and err["exit_code"] in (1, 4) and not err.get("path"):
                bad("the cause is in the draft, but error.path is missing (section 5.1)")
        ask = env_["ask_user"]
        if ask and ask.get("default") is not None and ask["default"] not in [o["id"] for o in ask["options"]]:
            bad("ask_user.default is not the id of one of its options")
        command = env_["command"]
        suggested = set(env_["next"] or [])
        if command in ("validate", "try") and not env_["ok"] and suggested & {"build", "sample"}:
            bad("next suggests build or sample after a failed validate or try (section 4.3)")
        if command not in NEEDS_DRAFT and suggested & NEEDS_DRAFT:
            bad("next suggests a command that needs a draft in a response to a command without one (section 4.3)")
        for card in (env_["data"] or {}).get("cards", []) if env_["ok"] else []:
            if self.draft_version and card["example"]["draft_version"] != self.draft_version:
                bad(f"card {card['item']}: draft_version {card['example']['draft_version']} is not the current "
                    f"{self.draft_version}")
        lang = env_["user_terms"]["lang"].lower()
        codes = [d["code"] for d in env_["diagnostics"]]
        ui = ((env_["data"] or {}).get("ui_lang") if command == "hello" and env_["ok"] else None)
        if ui is not None and lang != str(ui.get("used", "")).lower():
            bad(f"user_terms.lang is {lang}, but hello.data.ui_lang.used is {ui.get('used')} (section 8)")
        if code == 2:
            return
        if "--ui-lang" in argv:
            asked = argv[argv.index("--ui-lang") + 1].lower().split("-")
            chain = ["-".join(asked[:n]) for n in range(len(asked), 0, -1)]
            if lang not in chain and "C5S-LANG-003" not in codes and "C5S-LANG-002" not in codes:
                bad(f"user_terms.lang is {lang}, not the requested interface language {'-'.join(asked)}, and there "
                    "is no C5S-LANG-003 warning (section 8)")
        elif self.ui_default and ui is None:
            if lang != self.ui_default:
                bad(f"user_terms.lang is {lang}, but hello read the interface language {self.ui_default} from the "
                    "application's settings (section 8)")
        elif "--user-lang" in argv and ui is None:
            asked = argv[argv.index("--user-lang") + 1].lower().split("-")
            chain = ["-".join(asked[:n]) for n in range(len(asked), 0, -1)]
            if lang not in chain and "C5S-LANG-002" not in codes:
                bad(f"user_terms.lang is {lang}, not the requested {'-'.join(asked)}, and there is no "
                    "C5S-LANG-002 warning (section 8)")

    # ── a list of commands of your own ──
    def run(self, cases, env=None) -> dict:
        for argv in cases:
            first = self.call(argv, env)
            again = self.call(argv, env)
            if first is not None and _strip(first) != _strip(again):
                self.report["problems"].append(f"{' '.join(argv)}: not deterministic (same input, different JSON)")
        return self.report

    # ── everything, by level ──
    def run_all(self, items, extra_cases=(), seeded_draft=None, bad_draft=None) -> dict:
        """Core checks always; Full checks when hello declares full. ``seeded_draft`` is a draft text with
        ``{SECRET}`` inside a value; ``bad_draft`` is a draft text that validate must reject with a path."""
        problems = self.report["problems"]
        lang = ["--user-lang", self.user_lang]
        no_env = {"C5S_USER_LANG": None}
        hello = self.call(["hello"] + lang, env=no_env) or {}
        data = hello.get("data") or {}
        self.draft_version = (data.get("draft") or {}).get("current")
        ui = data.get("ui_lang")
        if isinstance(ui, dict) and ui.get("source") == "app_settings":
            self.ui_default = str(ui.get("used", "")).lower() or None
        level = data.get("conformance", "core")
        cases = [["hello"], ["guide"], ["capabilities"], ["explain"] + list(items)]
        cases += [["explain", item] for item in items] + [list(c) for c in extra_cases]
        self.run([c + lang for c in cases], env=no_env)
        for case in cases[:4]:                          # without any language: C5S-LANG-001
            env_ = self.call(case, env=no_env)
            if env_ and "C5S-LANG-001" not in [d.get("code") for d in env_.get("diagnostics", [])]:
                problems.append(f"{' '.join(case)}: no --user-lang and no C5S-LANG-001 warning (section 8)")
        about_env = self.call(["about"] + lang, env=no_env)
        if about_env and about_env.get("ok"):           # optional command (section 16): check when implemented
            self.run([["about"] + lang], env=no_env)
            no_lang_about = self.call(["about"], env=no_env)
            if no_lang_about and "C5S-LANG-001" not in [d.get("code") for d in no_lang_about.get("diagnostics", [])]:
                problems.append("about: no --user-lang and no C5S-LANG-001 warning (section 8)")
        elif about_env and (about_env.get("error") or {}).get("exit_code") != 2:
            problems.append("about: failed with an exit code other than 2 (section 16)")
        self.call(["hello", "--user-lang", "qaa"], env=no_env)   # private-use tag: C5S-LANG-002 unless it exists
        if isinstance(ui, dict):                        # the optional --ui-lang (section 8)
            self._ui_lang(items, lang, no_env)
        for wrong in (["no-such-command"] + lang, ["explain", "no.such.item.c5s"] + lang):
            env_ = self.call(wrong, env=no_env)
            if env_ and env_.get("ok"):
                problems.append(f"{' '.join(wrong)}: should fail, but ok is true")
        if data.get("capabilities_hash") is not None:
            caps = self.call(["capabilities"] + lang, env=no_env) or {}
            if (caps.get("data") or {}).get("hash") not in (None, data["capabilities_hash"]):
                problems.append("hello.capabilities_hash differs from the hash of capabilities (section 14)")
        self._timing(["hello"] + lang, ["explain", items[0]] + lang if items else None)
        if level.startswith("full"):
            self._full(items, lang, seeded_draft, bad_draft)
        return self.report

    def _ui_lang(self, items, lang, no_env):
        """The interface language: another one than the conversation, and one that does not exist."""
        problems = self.report["problems"]
        other = "en" if self.user_lang.lower().split("-")[0] != "en" else "es"
        for case in (["hello"], ["explain"] + list(items[:1])):
            env_ = self.call(case + lang + ["--ui-lang", other], env=no_env)
            if not env_:
                continue
            if case == ["hello"]:
                ui = (env_.get("data") or {}).get("ui_lang") or {}
                if ui.get("source") != "argument" or (ui.get("requested") or "").lower() != other:
                    problems.append(f"hello --ui-lang {other}: ui_lang does not report it as the argument "
                                    "(section 8)")
                if ((env_.get("data") or {}).get("user_lang") or {}).get("used", "").lower().split("-")[0] != \
                        self.user_lang.lower().split("-")[0]:
                    problems.append("--ui-lang changed user_lang: --user-lang is still the conversation (section 8)")
        env_ = self.call(["hello"] + lang + ["--ui-lang", "qaa"], env=no_env)
        if env_ and env_.get("ok") and "C5S-LANG-003" not in [d["code"] for d in env_["diagnostics"]] and \
                env_["user_terms"]["lang"].lower() != "qaa":
            problems.append("hello --ui-lang qaa: no C5S-LANG-003 warning for an interface language it does not "
                            "have (section 8)")

    def _timing(self, *cases):
        for case in [c for c in cases if c]:
            times = sorted((self.call(case) or {}).get("elapsed_ms", 0) for _ in range(self.timing_runs))
            p95 = times[max(0, int(round(len(times) * 0.95)) - 1)]
            self.report["p95_ms"][case[0]] = p95
            if p95 > self.max_ms:
                self.report["warnings"].append(f"{case[0]}: p95 {p95} ms (SHOULD be at most {self.max_ms})")

    def _full(self, items, lang, seeded_draft, bad_draft):
        problems = self.report["problems"]
        explained = self.call(["explain"] + list(items) + lang) or {}
        drafts = [c["example"]["draft"] for c in (explained.get("data") or {}).get("cards", [])]
        with tempfile.TemporaryDirectory() as tmp:
            for n, draft in enumerate(drafts):          # everything valid builds (section 6.5)
                path = Path(tmp) / f"draft{n}.txt"
                path.write_text(draft if isinstance(draft, str) else json.dumps(draft), encoding="utf-8")
                checked = self.call(["validate", "--input", str(path)] + lang, expect_draft_path=True) or {}
                if not checked.get("ok"):
                    problems.append(f"card example {n} does not pass validate (section 6.6)")
                    continue
                for command in ("build", "sample", "preview"):
                    out = Path(tmp) / f"out{n}-{command}"
                    argv = [command, "--input", str(path), "--out", str(out)] + lang
                    done = self.call(argv, expect_draft_path=True) or {}
                    if command != "build" and (done.get("error") or {}).get("exit_code") == 2:
                        continue                         # sample is a SHOULD and preview a MAY at Full
                    if not done.get("ok"):
                        problems.append(f"card example {n}: validate accepted it, but {command} failed (section 6.5)")
                        continue
                    self._written(done, out, command)
                    again = self.call(argv) or {}
                    if (again.get("error") or {}).get("exit_code") != 7:
                        problems.append(f"{command} over existing files without --overwrite did not exit 7 (6.4)")
            if seeded_draft:                             # the seeded draft (section 9)
                path = Path(tmp) / "seeded.txt"
                path.write_text(seeded_draft.replace("{SECRET}", SECRET), encoding="utf-8")
                for command in ("validate", "try"):
                    env_ = self.call([command, "--input", str(path)] + lang, expect_draft_path=True)
                    if SECRET in json.dumps(env_):
                        problems.append(f"{command}: the seeded secret came back in the response (section 9)")
            if bad_draft:                                # a draft that must fail, with its path
                path = Path(tmp) / "bad.txt"
                path.write_text(bad_draft, encoding="utf-8")
                env_ = self.call(["validate", "--input", str(path)] + lang, expect_draft_path=True)
                if env_ and env_.get("ok"):
                    problems.append("validate accepted the draft that must be rejected")

    def _written(self, env_, out, command):
        for entry in (env_.get("data") or {}).get("written", []):
            path = Path(entry["path"])
            if not path.is_absolute():
                path = out / path.name if (out / path.name).exists() else Path.cwd() / path
            if not path.exists():
                self.report["problems"].append(f"{command}: data.written lists {entry['path']}, which does not exist")
                continue
            content = path.read_bytes()
            if len(content) != entry["bytes"] or hashlib.sha256(content).hexdigest() != entry["sha256"]:
                self.report["problems"].append(f"{command}: bytes or sha256 of {entry['path']} do not match")
