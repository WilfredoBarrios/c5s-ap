"""Council of advisors 0.2: validate every example against its schema, and compute seals and fingerprints.

    python extensions/council/check_examples.py            # check
    python extensions/council/check_examples.py --update   # rewrite the computed hashes into the examples

It checks that:
- every schema is a valid JSON Schema 2020-12, and every example is valid against its schema (with ``jsonschema``;
  the Council schemas reuse ``schemas/1.0`` through ``$ref``);
- the seal of every sealed section is the SHA-256 of the RFC 8785 canonical form of its seal input (section 9.3),
  and the status written in each recipe is the status the lead derives from the seals (section 9.4);
- the build fingerprint is the SHA-256 of the canonical form of its fingerprint input (section 14);
- every JSON block of ``extensions/council-of-advisors*.md`` is preceded by ``<!-- example: file -->`` (and equal to
  that example) or ``<!-- schema: name -->`` (and valid against it), and every example is ASCII-only.

Requires ``jsonschema`` (``pip install jsonschema``). License: MIT. Copyright (c) 2026 Wilfredo Barrios / Coding5s.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
except ImportError:                                     # pragma: no cover - explained to the user
    sys.exit("check_examples.py needs jsonschema: pip install jsonschema")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
EXAMPLES = HERE / "examples"
BASE = "https://raw.githubusercontent.com/WilfredoBarrios/c5s-ap/main/extensions/council/schemas/"
BASE_10 = "https://raw.githubusercontent.com/WilfredoBarrios/c5s-ap/v1.0/schemas/1.0/"

# example file -> schema (file name, optional JSON Pointer inside it)
MANIFEST = {
    "council-registry.json": ("council-registry.schema.json", ""),
    "directory-card.symbolic.json": ("directory-card.schema.json", ""),
    "directory-card.plot.json": ("directory-card.schema.json", ""),
    "directory.lead-hello.json": ("directory-card.schema.json", "/$defs/directory"),
    "storehouse-entry.precision.json": ("storehouse-entry.schema.json", ""),
    "route.matched.json": ("route.schema.json", ""),
    "route.ambiguous.json": ("route.schema.json", ""),
    "route.uncovered.json": ("route.schema.json", ""),
    "seal-input.ode.json": ("seal.schema.json", "/$defs/seal_input"),
    "seal.ode.json": ("seal.schema.json", ""),
    "council-recipe.stale.json": ("council-recipe.schema.json", ""),
    "council-recipe.ready.json": ("council-recipe.schema.json", ""),
    "council-recipe.projection-chart.json": ("council-recipe.schema.json", ""),
    "status.stale.json": ("status.schema.json", ""),
    "status.questions.json": ("status.schema.json", ""),
    "build-report.committed.json": ("build-report.schema.json", ""),
    "envelope.lead-search.json": (BASE_10 + "envelope.json", ""),
}


# ── RFC 8785 (JSON Canonicalization Scheme) ──────────────────────────────────
def _number(value) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(value)
    if isinstance(value, int):
        if abs(value) > 2 ** 53:
            raise ValueError("integers above 2^53 are not interoperable in JCS")
        return str(value)
    if not math.isfinite(value):
        raise ValueError("NaN and Infinity are not JSON")
    if value == 0:
        return "0"
    text = repr(abs(value))                             # shortest round-trip digits, as ECMAScript uses
    body, _, exp = text.partition("e")
    whole, _, frac = body.partition(".")
    raw = whole + frac
    n = len(whole) + int(exp or 0) - (len(raw) - len(raw.lstrip("0")))   # value = 0.mantissa * 10^n
    mantissa = raw.strip("0")
    k = len(mantissa)
    sign = "-" if value < 0 else ""
    if k <= n <= 21:
        return sign + mantissa + "0" * (n - k)
    if 0 < n <= 21:
        return sign + mantissa[:n] + "." + mantissa[n:]
    if -6 < n <= 0:
        return sign + "0." + "0" * (-n) + mantissa
    exp = n - 1
    body = mantissa[0] + ("." + mantissa[1:] if k > 1 else "")
    return f"{sign}{body}e{'+' if exp >= 0 else '-'}{abs(exp)}"


def _string(text: str) -> str:
    out = ['"']
    for ch in text:
        code = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif code < 0x20:
            out.append({8: "\\b", 9: "\\t", 10: "\\n", 12: "\\f", 13: "\\r"}.get(code, f"\\u{code:04x}"))
        else:
            out.append(ch)
    return "".join(out) + '"'


def canonical(value) -> bytes:
    """The RFC 8785 serialization of ``value``, as UTF-8 bytes."""
    def walk(v):
        if v is None:
            return "null"
        if v is True:
            return "true"
        if v is False:
            return "false"
        if isinstance(v, str):
            return _string(v)
        if isinstance(v, (int, float)):
            return _number(v)
        if isinstance(v, list):
            return "[" + ",".join(walk(i) for i in v) + "]"
        if isinstance(v, dict):
            keys = sorted(v, key=lambda k: k.encode("utf-16-be"))
            return "{" + ",".join(_string(k) + ":" + walk(v[k]) for k in keys) + "}"
        raise TypeError(type(v))
    return walk(value).encode("utf-8")


def sha256(value) -> str:
    return "sha256:" + hashlib.sha256(canonical(value)).hexdigest()


# ── seals, status and fingerprint (sections 9 and 14) ────────────────────────
def seal_input(name, section, card, storehouse, upstream_hashes):
    return {"council_seal": "0.2", "section": name, "advisor_id": card["advisor_id"],
            "advisor_version": card["version"], "schema_version": card["schema_version"],
            "content": section["content"],
            "storehouse": {k["key"]: storehouse[k["key"]]["revision"] for k in card["needs_storehouse"]
                           if k["key"] in storehouse},
            "inputs": upstream_hashes}


def topological(sections):
    """Kahn's algorithm; ties are broken by section name (code point order)."""
    deps = {n: sorted({p["from"].split(".")[0] for p in s["inputs"].values()}) for n, s in sections.items()}
    order, done = [], set()
    while len(order) < len(sections):
        ready = sorted(n for n in sections if n not in done and all(d in done for d in deps[n]))
        if not ready:
            raise ValueError("cycle between sections")
        order.append(ready[0])
        done.add(ready[0])
    return order, deps


def derive(recipe, cards, update=False):
    """The status the lead derives for every section; with update, also the seals it would expect."""
    secs, store = recipe["sections"], recipe["storehouse"]
    order, deps = topological(secs)
    status, expected = {}, {}
    for name in order:
        sec = secs[name]
        card = cards[sec["advisor_id"]]
        ups = {port: (secs[p["from"].split(".")[0]].get("seal") or {}).get("hash", "missing")
               for port, p in sec["inputs"].items()}
        seal = sec.get("seal")
        if seal is None:
            status[name] = sec["status"] if sec["status"] in ("draft", "failed") else "draft"
            continue
        if update:                                      # seal as the specialist gave it: its recorded revisions
            seal["inputs"] = ups
            seal["hash"] = sha256(seal_input(name, sec, card, {k: {"revision": r} for k, r in
                                                               seal["storehouse"].items()}, ups))
        now = seal_input(name, sec, card, store, ups)
        expected[name] = sha256(now)
        if any(status[d] in ("draft", "stale", "failed") for d in deps[name]) or expected[name] != seal["hash"]:
            status[name] = "stale"
        elif sec["status"] == "failed":
            status[name] = "failed"
        else:
            status[name] = "ready" if all(status[d] == "ready" for d in deps[name]) else "validated"
    return status, expected


def project(recipe, name, cards):
    """What the interpreter sends to the owner of ``name`` (section 7.4): the section, the sections it takes
    inputs from, and the Storehouse keys its specialist declared; the header is kept."""
    sec = recipe["sections"][name]
    needed = [k["key"] for k in cards[sec["advisor_id"]]["needs_storehouse"]]
    ups = {p["from"].split(".")[0] for p in sec["inputs"].values()}
    return {**{k: v for k, v in recipe.items() if k not in ("storehouse", "sections")},
            "storehouse": {k: v for k, v in recipe["storehouse"].items() if k in needed},
            "sections": {n: s for n, s in recipe["sections"].items() if n == name or n in ups}}


def fingerprint_input(recipe, cards, lead):
    return {"council_fingerprint": "0.2", "c5s_ap": "1.0", "app": lead,
            "advisors": {s["advisor_id"]: cards[s["advisor_id"]]["version"] for s in recipe["sections"].values()},
            "schemas": {n: cards[s["advisor_id"]]["schema_version"] for n, s in recipe["sections"].items()},
            "sections": {n: s["seal"]["hash"] for n, s in recipe["sections"].items()},
            "storehouse": {k: {"value": e["value"], "revision": e["revision"]} for k, e in recipe["storehouse"].items()}}


# ── checks ───────────────────────────────────────────────────────────────────
def registry():
    resources = []
    for folder in (HERE / "schemas", ROOT / "schemas" / "1.0"):
        for path in sorted(folder.glob("*.json")):
            schema = json.loads(path.read_text(encoding="utf-8"))
            resources.append((schema["$id"], Resource.from_contents(schema)))
    return Registry().with_resources(resources)


def validator(reg, schema_name, pointer):
    uri = schema_name if schema_name.startswith("https://") else BASE + schema_name
    return Draft202012Validator({"$ref": uri + ("#" + pointer if pointer else "")}, registry=reg)


def load(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


def main(update=False) -> int:
    problems = []
    reg = registry()
    for path in sorted((HERE / "schemas").glob("*.json")):
        try:
            Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))
        except Exception as exc:                        # noqa: BLE001
            problems.append(f"schemas/{path.name}: not a valid JSON Schema ({exc})")
    cards = {c["advisor_id"]: c for c in (load("directory-card.symbolic.json"), load("directory-card.plot.json"))}
    lead = {"name": "example-lead", "version": "0.2.0"}

    # seals: the standalone example, then every recipe
    seal_in = load("seal-input.ode.json")
    seal = load("seal.ode.json")
    if update:
        seal["hash"] = sha256(seal_in)
        (EXAMPLES / "seal.ode.json").write_text(json.dumps(seal, indent=2) + "\n", encoding="utf-8")
    if seal["hash"] != sha256(seal_in):
        problems.append(f"seal.ode.json: hash is {seal['hash']}, computed {sha256(seal_in)}")
    for name in ("council-recipe.ready.json", "council-recipe.stale.json"):
        recipe = load(name)
        status, expected = derive(recipe, cards, update)
        if update:
            (EXAMPLES / name).write_text(json.dumps(recipe, indent=2) + "\n", encoding="utf-8")
        for sec, value in status.items():
            if recipe["sections"][sec]["status"] != value:
                problems.append(f"{name}: section {sec} says {recipe['sections'][sec]['status']}, the seals give {value}")
    projected = project(load("council-recipe.stale.json"), "chart", cards)
    if update:
        (EXAMPLES / "council-recipe.projection-chart.json").write_text(json.dumps(projected, indent=2) + "\n",
                                                                         encoding="utf-8")
    elif projected != load("council-recipe.projection-chart.json"):
        problems.append("council-recipe.projection-chart.json is not the projection of the stale recipe for chart")
    ready = load("council-recipe.ready.json")
    for sec, s in ready["sections"].items():
        if s["seal"]["hash"] != derive(ready, cards)[1][sec]:
            problems.append(f"council-recipe.ready.json: the seal of {sec} does not match")
    if load("seal.ode.json")["hash"] != ready["sections"]["ode"]["seal"]["hash"]:
        problems.append("seal.ode.json and the ode seal of council-recipe.ready.json differ")
    report = load("build-report.committed.json")
    fp = sha256(fingerprint_input(ready, cards, lead))
    if update:
        report["build"]["fingerprint"] = fp
        (EXAMPLES / "build-report.committed.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    elif report["build"]["fingerprint"] != fp:
        problems.append(f"build-report.committed.json: fingerprint differs from the computed {fp}")

    # every example against its schema, and ASCII-only
    for path in sorted(EXAMPLES.glob("*.json")):
        if path.name not in MANIFEST:
            problems.append(f"examples/{path.name}: not in the manifest")
            continue
        if not path.read_bytes().isascii():
            problems.append(f"examples/{path.name}: not ASCII-only")
        schema_name, pointer = MANIFEST[path.name]
        value = json.loads(path.read_text(encoding="utf-8"))
        for err in validator(reg, schema_name, pointer).iter_errors(value):
            problems.append(f"examples/{path.name}: {'/'.join(map(str, err.absolute_path))}: {err.message}")
    route_check = validator(reg, "route.schema.json", "")
    for err in route_check.iter_errors(load("envelope.lead-search.json")["data"]["route"]):
        problems.append(f"envelope.lead-search.json data.route: {err.message}")

    # the JSON blocks of the specification
    blocks = 0
    for spec in sorted((ROOT / "extensions").glob("council-of-advisors*.md")):
        lines = spec.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if line.strip() not in ("```json", "```yaml"):
                continue
            blocks += 1
            end = next(j for j in range(i + 1, len(lines)) if lines[j].strip() == "```")
            text = "\n".join(lines[i + 1:end])
            where = f"{spec.name}:{i + 1}"
            mark = re.match(r"<!-- (example|schema): ([^ ]+) -->", lines[i - 1].strip())
            if line.strip() == "```yaml" or not mark:
                problems.append(f"{where}: every block must be JSON and carry an example or schema marker")
                continue
            try:
                value = json.loads(text)
            except ValueError as exc:
                problems.append(f"{where}: not valid JSON ({exc})")
                continue
            if mark.group(1) == "example":
                if value != load(mark.group(2)):
                    problems.append(f"{where}: differs from examples/{mark.group(2)}")
            else:
                name, _, pointer = mark.group(2).partition("#")
                schema_name = BASE_10 + name[4:] + ".json" if name.startswith("1.0/") else name + ".schema.json"
                for err in validator(reg, schema_name, pointer).iter_errors(value):
                    problems.append(f"{where}: {err.message}")
    for problem in problems:
        print("FAIL", problem)
    print(f"seal of examples/seal.ode.json: {sha256(seal_in)}")
    print(f"build fingerprint: {fp}")
    print(f"{len(list((HERE / 'schemas').glob('*.json')))} schemas, {len(MANIFEST)} examples, "
          f"{blocks} specification blocks: {'OK' if not problems else str(len(problems)) + ' problems'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(update="--update" in sys.argv[1:]))
