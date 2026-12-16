# Minimal advisor (Core level)

A complete C5S-AP 1.0 advisor at the **Core** level, in about 200 lines of standard-library Python. It advises on a fictitious unit converter, *Tiny Units*: no real application is involved. Use it as a starting point for your own advisor, and as a template for `guide` and `capabilities`.

| Command | What it returns |
|---|---|
| `hello` | Protocol versions, level, limits, `user_lang`, `capabilities_hash`, draft versions and the full `user_terms` with its `hash` |
| `about` | Optional: what C5S-AP is (shown here as an example for when the user asks) |
| `guide` | The method for the agent, including `--user-lang` in every call and the optional `about` rule |
| `capabilities` | The map of topics and its `hash` |
| `explain <item...>` | Cards with verified examples (`length`, `mass`, `decimals`) |

It follows the rules that apply to Core: one ASCII-only JSON envelope per call, `diagnostics`, `--user-lang` in every command (with `C5S_USER_LANG` and the `C5S-LANG-001` warning), BCP 47 fallback (`es-GT` → `es` → `en`), `user_terms` with `hash`, exit codes with `error.exit_code`, and no internal details in errors (exit code 8 with `support_id`).

## Run it

```
python examples/minimal-advisor/advisor.py hello --user-lang es-GT
python examples/minimal-advisor/advisor.py explain length decimals --user-lang es
```

## Test it

```
python examples/minimal-advisor/test_minimal_advisor.py
```

It checks that every card example gives the result it promises, and runs the [contract test](../../contract-test/) twice: as a separate process (real output bytes) and in the same process (no network, no standard input). Python 3.10 or newer.

## License

MIT (see `LICENSE`).
