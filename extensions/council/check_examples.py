"""Council of advisors 0.2.1: validate every example against its schema, and compute seals and fingerprints.

    python extensions/council/check_examples.py            # check
    python extensions/council/check_examples.py --update   # rewrite the computed hashes into the examples

It checks that:
- every schema is a valid JSON Schema 2020-12, and every example is valid against its schema (with ``jsonschema``;
  the Council schemas reuse ``schemas/1.0`` through ``$ref``);
- the seal of every sealed section is the SHA-256 of the RFC 8785 canonical form of its seal input (section 9.3),
  and the status written in each recipe is the status the lead derives from the seals (section 9.4);
- the build fingerprint is the SHA-256 of the canonical form of its fingerprint input (section 14);
- the lead catches the negative cases: a Storehouse key it did not define (CNC-STO-004), a value changed with the
  same revision, a changed section (both make their users stale); meaning texts are not compared;
- every card's section_schema_hash is the hash of the schema its explain --schema returns, every section of a recipe
  is owned by the card of its advisor_id (CNC-OWN-001) and valid against that schema, and no section is owned twice
  (CNC-OWN-002);
- the answers to the shared questions go to /storehouse/<key>/value, and the lead turns an option into a value of the
  key's type (its value, or its id converted), or rejects it with CNC-STO-002;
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
    "section-schema.ode.json": ("directory-card.schema.json", "/$defs/section_schema_answer"),
    "section-schema.chart.json": ("directory-card.schema.json", "/$defs/section_schema_answer"),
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
def storehouse_used(card, storehouse):
    """{key: {revision, value_hash}} of every key of the card's needs_storehouse present in the Storehouse."""
    return {k["key"]: {"revision": storehouse[k["key"]]["revision"], "value_hash": sha256(storehouse[k["key"]]["value"])}
            for k in card["needs_storehouse"] if k["key"] in storehouse}


def seal_input(name, section, card, used, upstream_hashes):
    return {"council_seal": "0.2", "section": name, "advisor_id": card["advisor_id"],
            "advisor_version": card["version"], "schema_version": card["sections"][name]["schema_version"],
            "content": section["content"], "storehouse": used, "inputs": upstream_hashes}


def directory_problems(directory):
    """What the lead checks in every available card against its own Storehouse keys (section 8): the key name is
    the identifier; an undefined key is CNC-STO-004 and another type CNC-STO-003. Meaning texts are not compared."""
    defined = {k["key"]: k["type"] for k in directory["storehouse_keys"]}
    found = []
    for adv in directory["advisors"]:
        for k in (adv.get("card") or {}).get("needs_storehouse", []):
            if k["key"] not in defined:
                found.append(("CNC-STO-004", adv["advisor_id"], k["key"]))
            elif k["type"] != defined[k["key"]]:
                found.append(("CNC-STO-003", adv["advisor_id"], k["key"]))
    return found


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
        if update:                                      # seal as the specialist gave it: its recorded Storehouse
            seal["inputs"] = ups
            seal["hash"] = sha256(seal_input(name, sec, card, seal["storehouse"], ups))
        now = seal_input(name, sec, card, storehouse_used(card, store), ups)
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
            "schemas": {n: cards[s["advisor_id"]]["sections"][n]["schema_version"] for n, s in recipe["sections"].items()},
            "sections": {n: s["seal"]["hash"] for n, s in recipe["sections"].items()},
            "storehouse": {k: {"value": e["value"], "revision": e["revision"]} for k, e in recipe["storehouse"].items()}}


def owners(cards):
    """{section: advisor_id}, and the sections owned twice (CNC-OWN-002)."""
    found, twice = {}, []
    for card in cards:
        for name in card["sections"]:
            if name in found:
                twice.append(name)
            found[name] = card["advisor_id"]
    return found, twice


def storehouse_answer(key_type, option):
    """What the lead writes at /storehouse/<key>/value for the option the user chose (section 8): the option's value,
    or its id converted to the key's type. None means CNC-STO-002."""
    checks = {"string": lambda v: isinstance(v, str), "boolean": lambda v: isinstance(v, bool),
              "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
              "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
              "array": lambda v: isinstance(v, list), "object": lambda v: isinstance(v, dict)}
    if "value" in option:
        return option["value"] if checks[key_type](option["value"]) else None
    text = option["id"]
    try:
        value = {"string": str, "integer": int, "number": float,
                 "boolean": {"true": True, "false": False}.__getitem__}[key_type](text)
    except (KeyError, ValueError):
        return None
    return value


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

    # the section schemas: explain --schema gives the schema; the card and the directory carry only its hash
    answers = {name: load(f"section-schema.{name}.json") for name in ("ode", "chart")}
    directory = load("directory.lead-hello.json")
    listed = {a["advisor_id"]: a["card"] for a in directory["advisors"] if a.get("card")}
    owned, twice = owners(cards.values())
    if twice:
        problems.append(f"sections owned twice (CNC-OWN-002): {twice}")
    for name, answer in answers.items():
        computed = sha256(answer["schema"])
        owner = owned.get(name)
        if update:
            answer["section_schema_hash"] = computed
            (EXAMPLES / f"section-schema.{name}.json").write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
            for card in (cards[owner], listed[owner]):
                card["sections"][name]["section_schema_hash"] = computed
        for where, card in (("card", cards[owner]), ("directory", listed[owner])):
            if card["sections"][name]["section_schema_hash"] != computed or answer["section_schema_hash"] != computed:
                problems.append(f"section {name}: the {where} hash is not the hash of its explain --schema ({computed})")
            if card["sections"][name]["schema_version"] != answer["schema_version"]:
                problems.append(f"section {name}: the {where} schema_version differs from explain --schema")
    if update:
        for owner, card in cards.items():
            (EXAMPLES / f"directory-card.{owner}.json").write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
        (EXAMPLES / "directory.lead-hello.json").write_text(json.dumps(directory, indent=2) + "\n", encoding="utf-8")
    if listed != cards:
        problems.append("directory.lead-hello.json does not list the same cards as directory-card.*.json")
    negative_own = json.loads(json.dumps(list(cards.values())))
    negative_own[1]["sections"]["ode"] = negative_own[0]["sections"]["ode"]
    if owners(negative_own)[1] != ["ode"]:
        problems.append("negative case: a section owned by two cards is not reported as CNC-OWN-002")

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
    if load("seal.ode.json") != ready["sections"]["ode"]["seal"]:
        problems.append("seal.ode.json and the ode seal of council-recipe.ready.json differ")
    if seal_in != seal_input("ode", ready["sections"]["ode"], cards["symbolic"],
                             storehouse_used(cards["symbolic"], ready["storehouse"]), {}):
        problems.append("seal-input.ode.json is not the seal input of ode in council-recipe.ready.json")

    # every section of a recipe: owned by its advisor_id (CNC-OWN-001) and valid against its section schema
    for name in ("council-recipe.ready.json", "council-recipe.stale.json"):
        for sec_name, sec in load(name)["sections"].items():
            if owned.get(sec_name) != sec["advisor_id"]:
                problems.append(f"{name}: section {sec_name} is not owned by {sec['advisor_id']} (CNC-OWN-001)")
            for err in Draft202012Validator(answers[sec_name]["schema"]).iter_errors(sec["content"]):
                problems.append(f"{name}: section {sec_name} is not valid against its schema: {err.message}")

    # the shared questions: the answer goes to the value, with the key's real type
    keys = {k["key"]: k["type"] for k in directory["storehouse_keys"]}
    asked = load("status.questions.json")
    for question in asked["questions"]:
        key = question["id"]
        if question["answer"]["path"] != f"/storehouse/{key}/value":
            problems.append(f"status.questions.json: the answer of {key} does not go to /storehouse/{key}/value")
        for option in question["options"]:
            if storehouse_answer(keys[key], option) is None:
                problems.append(f"status.questions.json: option {option['id']} of {key} is not a {keys[key]}")
    for key, entry in asked.get("storehouse_defaults", {}).items():
        if entry["from"] != "lead" or key in asked["storehouse_missing"]:
            problems.append(f"status.questions.json: the default of {key} must come from the lead and not be asked")
    if storehouse_answer("integer", {"id": "4"}) != 4 or storehouse_answer("integer", {"id": "four"}) is not None \
            or storehouse_answer("integer", {"id": "x", "value": "4"}) is not None:
        problems.append("negative case: an option that is not of the key's type is not rejected (CNC-STO-002)")

    # the directory, and the negative cases the lead must catch
    for code, adv, key in directory_problems(directory):
        problems.append(f"directory.lead-hello.json: {code} for {adv}, key {key}")
    negative = 3                                       # CNC-OWN-002 and the two storehouse_answer cases
    bad_dir = json.loads(json.dumps(directory))
    bad_dir["advisors"][1]["card"]["needs_storehouse"].append(
        {"key": "label_font", "type": "string", "meaning": "font of chart labels"})
    if [c for c, _, _ in directory_problems(bad_dir)] != ["CNC-STO-004"]:
        problems.append("negative case: a key the lead did not define is not reported as CNC-STO-004")
    negative += 1
    bad_dir = json.loads(json.dumps(directory))
    bad_dir["advisors"][0]["card"]["needs_storehouse"][0]["meaning"] = "another text, only documentation"
    if directory_problems(bad_dir):
        problems.append("negative case: a different meaning text must not be compared")
    negative += 1
    same_rev = json.loads(json.dumps(ready))
    same_rev["storehouse"]["user_lang"]["value"] = "en"          # changed value, same revision
    if derive(same_rev, cards)[0] != {"ode": "ready", "chart": "stale"}:
        problems.append("negative case: a value changed with the same revision does not make chart stale")
    negative += 1
    unused = json.loads(json.dumps(ready))
    unused["storehouse"]["seed"]["value"] = 7                     # a key no section uses
    if derive(unused, cards)[0] != {"ode": "ready", "chart": "ready"}:
        problems.append("negative case: a key no section uses must not make anything stale")
    negative += 1
    changed = json.loads(json.dumps(ready))
    changed["sections"]["ode"]["content"]["points"] = 52
    if derive(changed, cards)[0] != {"ode": "stale", "chart": "stale"}:
        problems.append("negative case: a changed section does not make its dependents stale")
    negative += 1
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
          f"{negative} negative cases, {blocks} specification blocks: {'OK' if not problems else str(len(problems)) + ' problems'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(update="--update" in sys.argv[1:]))
