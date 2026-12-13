"""C5S-AP 1.0 schemas: a small JSON Schema 2020-12 validator and the check of every example.

Run it from anywhere::

    python schemas/1.0/check_schemas.py

It checks that:
- every schema uses only the keywords this validator understands (so nothing is silently ignored);
- every file in ``examples/`` named ``<schema>.<name>.json`` is valid against ``<schema>.json``,
  and every file in ``examples/invalid/`` is rejected;
- every JSON block of the specification (``spec/*.md``) is preceded by ``<!-- schema: <name> -->``,
  is ASCII-only (as the wire output must be) and is valid against that schema.

Standard library only. The contract test imports ``load_schemas`` and ``validate`` from here.
License: MIT (see contract-test/LICENSE). Copyright (c) 2026 Wilfredo Barrios / Coding5s.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ANNOTATIONS = {"$schema", "$id", "$defs", "$comment", "title", "description", "default", "examples", "format"}
ASSERTIONS = {"$ref", "type", "enum", "const", "properties", "required", "additionalProperties", "items",
              "minItems", "maxItems", "contains", "minLength", "pattern", "minimum", "maximum",
              "allOf", "anyOf", "oneOf", "not", "if", "then", "else"}
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def load_schemas(folder: Path | str = HERE) -> dict:
    """Every ``*.json`` schema of the folder, by file name."""
    return {path.name: json.loads(path.read_text(encoding="utf-8")) for path in sorted(Path(folder).glob("*.json"))}


def unknown_keywords(schema, where="") -> list:
    problems = []
    if isinstance(schema, dict):
        for key, value in schema.items():
            if key not in ANNOTATIONS | ASSERTIONS:
                problems.append(f"{where}: unsupported keyword '{key}'")
            if key in ("properties", "$defs"):
                for name, sub in value.items():
                    problems += unknown_keywords(sub, f"{where}/{key}/{name}")
            elif key in ("allOf", "anyOf", "oneOf"):
                for i, sub in enumerate(value):
                    problems += unknown_keywords(sub, f"{where}/{key}/{i}")
            elif key in ("items", "additionalProperties", "contains", "not", "if", "then", "else"):
                problems += unknown_keywords(value, f"{where}/{key}")
    return problems


def _is_type(value, name) -> bool:
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[name])


def _resolve(ref, doc, schemas):
    file_part, _, pointer = ref.partition("#")
    target = schemas[file_part] if file_part else schemas[doc]
    name = file_part or doc
    for part in [p for p in pointer.split("/") if p]:
        target = target[part.replace("~1", "/").replace("~0", "~")]
    return target, name


def validate(value, schema, schemas: dict, doc: str, where: str = "") -> list:
    """The list of problems of ``value`` against ``schema`` (empty when it is valid)."""
    if schema is True or schema == {}:
        return []
    if schema is False:
        return [f"{where or '/'}: no value is allowed here"]
    out = []

    def bad(text):
        out.append(f"{where or '/'}: {text}")
    if "$ref" in schema:
        target, name = _resolve(schema["$ref"], doc, schemas)
        out += validate(value, target, schemas, name, where)
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_is_type(value, n) for n in names):
            bad(f"expected {'/'.join(names)}, got {type(value).__name__}")
            return out
    if "enum" in schema and value not in schema["enum"]:
        bad(f"{value!r} is not one of {schema['enum']}")
    if "const" in schema and (value != schema["const"] or type(value) is not type(schema["const"])):
        bad(f"{value!r} must be {schema['const']!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            bad("string is too short")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            bad(f"{value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            bad(f"{value} is below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            bad(f"{value} is above {schema['maximum']}")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                bad(f"missing required field '{key}'")
        props = schema.get("properties", {})
        for key, sub in value.items():
            if key in props:
                out += validate(sub, props[key], schemas, doc, f"{where}/{key}")
            elif "additionalProperties" in schema:
                out += validate(sub, schema["additionalProperties"], schemas, doc, f"{where}/{key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            bad(f"needs at least {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            bad(f"allows at most {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                out += validate(item, schema["items"], schemas, doc, f"{where}/{i}")
        if "contains" in schema and not any(not validate(i, schema["contains"], schemas, doc) for i in value):
            bad("no item matches 'contains'")
    for sub in schema.get("allOf", []):
        out += validate(value, sub, schemas, doc, where)
    if "anyOf" in schema and all(validate(value, s, schemas, doc, where) for s in schema["anyOf"]):
        bad("matches none of anyOf: " + "; ".join(validate(value, schema["anyOf"][-1], schemas, doc, where)))
    if "oneOf" in schema and sum(not validate(value, s, schemas, doc, where) for s in schema["oneOf"]) != 1:
        bad("must match exactly one of oneOf")
    if "not" in schema and not validate(value, schema["not"], schemas, doc, where):
        bad("matches a schema it must not match")
    if "if" in schema:
        branch = "then" if not validate(value, schema["if"], schemas, doc, where) else "else"
        if branch in schema:
            out += validate(value, schema[branch], schemas, doc, where)
    return out


def spec_blocks(path: Path):
    """``(line, schema_name, text)`` for every JSON block of a Markdown file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip() == "```json":
            marker = re.match(r"<!-- schema: ([a-z_]+) -->", lines[i - 1].strip()) if i else None
            end = next(j for j in range(i + 1, len(lines)) if lines[j].strip() == "```")
            yield i + 1, (marker.group(1) if marker else None), "\n".join(lines[i + 1:end])
            i = end
        i += 1


def main() -> int:
    schemas = load_schemas()
    problems = []
    for name, schema in schemas.items():
        problems += [f"{name}{p}" for p in unknown_keywords(schema)]
    examples = sorted((HERE / "examples").glob("*.json"))
    for path in examples:
        target = path.name.split(".")[0] + ".json"
        if target not in schemas:
            problems.append(f"examples/{path.name}: no schema named {target}")
            continue
        value = json.loads(path.read_text(encoding="utf-8"))
        problems += [f"examples/{path.name}{p}" for p in validate(value, schemas[target], schemas, target)]
    invalid = sorted((HERE / "examples" / "invalid").glob("*.json"))
    for path in invalid:
        target = path.name.split(".")[0] + ".json"
        value = json.loads(path.read_text(encoding="utf-8"))
        if not validate(value, schemas[target], schemas, target):
            problems.append(f"examples/invalid/{path.name}: should be rejected by {target}, but it passes")
    blocks = 0
    for spec in sorted((ROOT / "spec").glob("*.md")):
        for line, name, text in spec_blocks(spec):
            blocks += 1
            where = f"spec/{spec.name}:{line}"
            if not name:
                problems.append(f"{where}: JSON block without <!-- schema: name --> marker")
                continue
            if not text.isascii():
                problems.append(f"{where}: the example is not ASCII-only")
            try:
                value = json.loads(text)
            except ValueError as exc:
                problems.append(f"{where}: not valid JSON ({exc})")
                continue
            problems += [f"{where}{p}" for p in validate(value, schemas[name + ".json"], schemas, name + ".json")]
    for problem in problems:
        print("FAIL", problem)
    print(f"{len(schemas)} schemas, {len(examples)} examples, {len(invalid)} invalid examples, "
          f"{blocks} specification blocks: "
          f"{'OK' if not problems else str(len(problems)) + ' problems'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
