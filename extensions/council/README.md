# Council of advisors 0.2 · schemas and examples

Machine-readable companion of [council-of-advisors.md](../council-of-advisors.md) ([español](../council-of-advisors.es.md)). Experimental draft; not part of C5S-AP 1.0.

| Folder or file | What it holds |
|---|---|
| [schemas/](schemas/) | JSON Schema 2020-12: `council-registry`, `directory-card` (with `$defs/directory`), `route`, `council-recipe`, `storehouse-entry`, `seal` (with `$defs/seal_input`), `status`, `build-report`. They reuse [schemas/1.0/](../../schemas/1.0/) through `$ref` |
| [examples/](examples/) | One valid example per schema, a complete recipe (`council-recipe.stale.json`), its projection for one specialist, a ready recipe and its build report |
| [check_examples.py](check_examples.py) | Validates every example, recomputes every seal (RFC 8785 + SHA-256), the states of each recipe, the projection and the build fingerprint, and checks every JSON block of the specification |

## Running the check

`check_examples.py` needs Python 3.9 or later and `jsonschema`. Install it in a virtual environment, not in the system Python:

```
python -m venv .venv
.venv\Scripts\python -m pip install jsonschema
.venv\Scripts\python extensions\council\check_examples.py
```

(On Linux or macOS: `.venv/bin/python`.) Expected output:

```
seal of examples/seal.ode.json: sha256:d90e57a8b3f559a6d15ce73545b5dca26ef8a5b99f6883f38cea8fdd36e9f34a
build fingerprint: sha256:8cb40719e71ddb17adcad0bdf57414e2e93cdd10f8e30c1ffaa2e0d76544b566
8 schemas, 17 examples, 16 specification blocks: OK
```

After editing an example, `check_examples.py --update` rewrites the computed hashes (seals, projection and fingerprint) and the check must pass again.

## Using the code in an advisor

`canonical()` (RFC 8785) and `sha256()` can be copied into a lead or a specialist to compute seals; `derive()` shows how a lead derives the state of every section from the recipe alone, and `project()` what the interpreter sends to one specialist.

## License

`check_examples.py`, the schemas and the examples: MIT (see [LICENSE](../../LICENSE)). The specification texts: CC BY 4.0.
