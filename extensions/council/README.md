# Council of advisors 0.2.1 · schemas and examples

Machine-readable companion of [council-of-advisors.md](../council-of-advisors.md) ([español](../council-of-advisors.es.md)). Experimental draft; not part of C5S-AP 1.0.

| Folder or file | What it holds |
|---|---|
| [schemas/](schemas/) | JSON Schema 2020-12: `council-registry`, `directory-card` (with `$defs/directory` and `$defs/section_schema_answer`), `route`, `council-recipe`, `storehouse-entry`, `seal` (with `$defs/seal_input`), `status`, `build-report`. They reuse [schemas/1.0/](../../schemas/1.0/) through `$ref` |
| [examples/](examples/) | One valid example per schema, the answer of `explain --schema` for each section, a complete recipe (`council-recipe.stale.json`), its projection for one specialist, a ready recipe and its build report |
| [check_examples.py](check_examples.py) | Validates every example, recomputes every seal (RFC 8785 + SHA-256), the states of each recipe, the projection, the build fingerprint and the hash of each section schema, checks ownership and the typed answers of the shared questions, and checks every JSON block of the specification |

## Running the check

`check_examples.py` needs Python 3.9 or later and `jsonschema`. Install it in a virtual environment, not in the system Python:

```
python -m venv .venv
.venv\Scripts\python -m pip install jsonschema
.venv\Scripts\python extensions\council\check_examples.py
```

(On Linux or macOS: `.venv/bin/python`.) Expected output:

```
seal of examples/seal.ode.json: sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03
build fingerprint: sha256:25e8448014b9f1737016d4f5b2609848cacae44992fc0bc2bc482dcfc7df580f
8 schemas, 19 examples, 8 negative cases, 16 specification blocks: OK
```

After editing an example, `check_examples.py --update` rewrites the computed hashes (seals, projection, fingerprint and section schema hashes) and the check must pass again.

## Using the code in an advisor

`canonical()` (RFC 8785) and `sha256()` can be copied into a lead or a specialist to compute seals; `derive()` shows how a lead derives the state of every section from the recipe alone, and `project()` what the interpreter sends to one specialist.

## License

`check_examples.py`, the schemas and the examples: MIT (see [LICENSE](../../LICENSE)). The specification texts: CC BY 4.0.
