# C5S-AP contract test

A generic, dependency-free contract test for any software that implements **C5S-AP 1.0**. It covers section 12 of the specification. Nothing in it belongs to one application.

## What it checks

**Always (Core):**
- Every response is valid against the JSON Schemas in [`schemas/1.0/`](../schemas/1.0/).
- The real output bytes are ASCII-only, with no BOM, and form exactly one JSON object.
- Every command accepts `--user-lang`; `user_terms.lang` matches the request (with its BCP 47 fallback) or the warning `C5S-LANG-002` says why (it also asks for the private-use language `qaa`); without a language, the warning `C5S-LANG-001` appears.
- If `hello` reports `ui_lang` (the optional `--ui-lang` of section 8): `user_terms.lang` equals `ui_lang.used`; with `--ui-lang` it follows that language while `user_lang` stays the conversation; an interface language it does not have brings `C5S-LANG-003`; and when `hello` read the language from the application's settings, the other responses follow it.
- Every `ok: false` carries `error.exit_code`, equal to the process exit code, and `error` is the first error of `diagnostics`.
- `path` is present when the cause is in the draft.
- `ask_user.default` is one of its options.
- `next` never suggests `build` or `sample` after a failed `validate` or `try`, and never suggests a command that needs a draft in a response to a command without one.
- Card examples are verified and written in the current `draft_version` (`hello.data.draft.current`).
- `hello.data.capabilities_hash` equals the hash of `capabilities`.
- `about` is optional (section 16): if the advisor implements it, it is checked like any other Core command; returning exit code 2 (unknown command) is accepted.
- Unknown commands and unknown items fail.
- The same command gives the same JSON twice, apart from `elapsed_ms`.
- With the in-process runner, no command reads standard input or opens a network connection.
- SHOULD (reported as warnings): about 8 KiB per normal response, and a p95 of 300 ms or less for `hello` and `explain`.

**When `hello` declares `full`:**
- Everything valid builds: every card draft that passes `validate` also passes `build`, `sample` and `preview` (each one if it exists), and `data.written` matches the files (bytes and SHA-256).
- Writing again over existing files without `--overwrite` exits with 7, for `build`, `sample` and `preview`.
- A seeded draft never gets the secret back in `validate` or `try`. You pass a valid draft with the marker `{SECRET}` inside one value; the test replaces it with a fictitious secret.
- A draft that must fail is rejected, with its `path`.

## Use

```python
from c5s_ap_contract import Contract, subprocess_runner

contract = Contract(subprocess_runner(["my-advisor.exe"]), user_lang="es")
report = contract.run_all(
    items=["some.item", "other.item"],              # items to explain
    seeded_draft=open("seeded.txt").read(),         # Full: a draft with {SECRET} inside a value
    bad_draft=open("broken.txt").read(),            # Full: a draft validate must reject
)
assert not report["problems"], report["problems"]
```

- A *runner* is any function `runner(argv, env=None) -> (exit_code, stdout)`; `stdout` is bytes or text, and `env` maps variable names to values (or to `None` to remove them).
- `subprocess_runner(prefix)` runs the advisor as a separate process with standard input closed, and returns the real bytes.
- `inprocess_runner(main)` runs `main(argv, environ)` in the same process and fails a command that touches the network or standard input.
- `run(cases)` checks a list of your own commands.
- `report["problems"]` lists broken MUST rules; `report["warnings"]` lists missed SHOULD rules.

The [minimal advisor](../examples/minimal-advisor/) shows a complete use (`test_minimal_advisor.py`).

What the contract test cannot check belongs to each application's own tests: that card examples really do what they say, coverage of the interface, randomly generated drafts and confidentiality (section 12 of the specification).

Python 3.10 or newer, standard library only.

## License

MIT (see `LICENSE`). The specification itself is CC BY 4.0.
