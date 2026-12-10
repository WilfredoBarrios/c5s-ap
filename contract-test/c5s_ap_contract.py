"""C5S-AP 1.0 generic contract test (section 12 of the protocol). Nothing here belongs to one application.

Use it from a test of any application::

    from c5s_ap_contract import Contract, subprocess_runner
    contract = Contract(subprocess_runner(["my-app.exe"]))
    report = contract.run([["hello", "--user-lang", "es"], ["about"], ["guide"], ["capabilities"],
                           ["explain", "some.item"], ["no-such-command"]])
    assert not report["problems"], report["problems"]

A runner is any function ``runner(argv) -> (exit_code, stdout_text)``. With ``inprocess_runner`` the test also
blocks the network and standard input while each command runs.

It checks the envelope and its types (section 4), the error object and its code (5.1), exit codes (5.2), ask_user
with exit code 5 (4.2), the size (about 2,000 tokens, 4.1), the timing of hello and explain (3.1), that the same
command gives the same JSON except elapsed_ms (3.1), that nothing reads stdin or uses the network, and that card
examples are verified (7). License: MIT.
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import socket
import subprocess
import sys
import time

ENVELOPE = {"c5s_ap": str, "app": dict, "command": str, "ok": bool, "data": (dict, type(None)),
            "error": (dict, type(None)), "ask_user": (dict, type(None)), "user_terms": dict,
            "next": (list, type(None)), "elapsed_ms": int}
ERROR_KEYS = {"code": str, "message": str, "suggestion": str, "path": str, "related": list}
CODE_RE = re.compile(r"^[A-Z]{2,4}-[A-Z]{2,4}-\d{3}$")
EXIT_CODES = range(0, 9)
FAST = ("hello", "explain")


def tokens(text: str) -> int:
    """A simple, stable estimate: one token every 4 characters."""
    return (len(text) + 3) // 4


def subprocess_runner(prefix: list, timeout: float = 120, env=None, cwd=None):
    """Runs ``prefix + argv`` as a separate process with standard input closed (nothing interactive)."""
    def run(argv):
        done = subprocess.run(list(prefix) + list(argv), capture_output=True, text=True, encoding="utf-8",
                              stdin=subprocess.DEVNULL, timeout=timeout, env=env, cwd=cwd)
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
    """``main(argv) -> exit code`` writing to ``sys.stdout``; it runs without network or standard input."""
    def run(argv):
        out = io.StringIO()
        with no_network_no_stdin(), contextlib.redirect_stdout(out):
            code = main(list(argv))
        return code, out.getvalue()
    return run


class Contract:
    def __init__(self, runner, max_tokens: int = 2000, tolerance: float = 1.25, max_ms: int = 300):
        self.runner, self.max_tokens, self.tolerance, self.max_ms = runner, max_tokens, tolerance, max_ms

    # ── one answer ──
    def check(self, argv, code, stdout) -> list:
        where = " ".join(argv) or "(no arguments)"
        problems = []

        def bad(text):
            problems.append(f"{where}: {text}")
        lines = [line for line in stdout.splitlines() if line.strip()]
        if len(lines) != 1:
            bad(f"stdout must be exactly one JSON object on one line, got {len(lines)} lines")
            if not lines:
                return problems
        try:
            env = json.loads(stdout)
        except ValueError as exc:
            bad(f"stdout is not JSON ({exc})")
            return problems
        if not isinstance(env, dict):
            bad("the response is not a JSON object")
            return problems
        for key, kind in ENVELOPE.items():
            if key not in env:
                bad(f"missing envelope field '{key}'")
            elif not isinstance(env[key], kind) or (kind is int and isinstance(env[key], bool)):
                bad(f"envelope field '{key}' has type {type(env[key]).__name__}")
        if problems:
            return problems
        if not isinstance(env["app"].get("name"), str) or not isinstance(env["app"].get("version"), str):
            bad("app must be {name, version}")
        if not isinstance(env["user_terms"].get("lang"), str) or not isinstance(env["user_terms"].get("terms"), dict):
            bad("user_terms must be {lang, terms}")
        if code not in EXIT_CODES:
            bad(f"exit code {code} is not a C5S-AP code (0-8)")
        if env["ok"]:
            if code != 0:
                bad(f"ok is true but the exit code is {code}")
            if env["data"] is None:
                bad("ok is true but data is null")
            if env["error"] is not None:
                bad("ok is true but error is not null")
        else:
            if code == 0:
                bad("ok is false but the exit code is 0")
            err = env["error"]
            if not isinstance(err, dict):
                bad("ok is false but error is null")
            else:
                for key, kind in ERROR_KEYS.items():
                    if not isinstance(err.get(key), kind):
                        bad(f"error.{key} is missing or not {kind.__name__}")
                if isinstance(err.get("code"), str) and not CODE_RE.match(err["code"]):
                    bad(f"error.code '{err.get('code')}' is not <APP>-<AREA>-<NNN>")
                if not str(err.get("suggestion") or "").strip():
                    bad("error.suggestion is empty")
        if (env["ask_user"] is not None) != (code == 5):
            bad(f"ask_user must be present exactly when the exit code is 5 (code {code})")
        if env["ask_user"] is not None:
            ask = env["ask_user"]
            for key in ("id", "question", "why", "options"):
                if key not in ask:
                    bad(f"ask_user.{key} is missing")
            for option in ask.get("options") or []:
                if not {"id", "label", "effect"} <= set(option):
                    bad("each ask_user option needs id, label and effect")
        size = tokens(stdout)
        if size > self.max_tokens * self.tolerance and not (env["data"] or {}).get("truncated"):
            bad(f"response is about {size} tokens (limit about {self.max_tokens}); page it")
        if env["command"] in FAST and env["elapsed_ms"] > self.max_ms:
            bad(f"{env['command']} took {env['elapsed_ms']} ms (limit {self.max_ms})")
        for item in (env["data"] or {}).get("cards", []) if isinstance(env["data"], dict) else []:
            example = item.get("example") or {}
            if example.get("verified") is not True:
                bad(f"card {item.get('item')}: example is not verified")
        return problems

    # ── a set of commands ──
    def run(self, cases) -> dict:
        report = {"cases": 0, "problems": [], "max_tokens": 0, "max_ms": {}}
        for argv in cases:
            argv = list(argv)
            started = time.perf_counter()
            try:
                code, stdout = self.runner(argv)
            except Exception as exc:                        # noqa: BLE001 - the test reports, it does not crash
                report["problems"].append(f"{' '.join(argv)}: the command raised {type(exc).__name__}: {exc}")
                continue
            wall = int((time.perf_counter() - started) * 1000)
            report["cases"] += 1
            report["problems"] += self.check(argv, code, stdout)
            report["max_tokens"] = max(report["max_tokens"], tokens(stdout))
            name = argv[0] if argv else ""
            report["max_ms"][name] = max(report["max_ms"].get(name, 0), wall)
            again = self.runner(argv)
            if again[0] != code or _strip(again[1]) != _strip(stdout):
                report["problems"].append(f"{' '.join(argv)}: not deterministic (same input, different JSON)")
        return report


def _strip(text):
    try:
        data = json.loads(text)
    except ValueError:
        return text
    if isinstance(data, dict):
        data.pop("elapsed_ms", None)
    return data
