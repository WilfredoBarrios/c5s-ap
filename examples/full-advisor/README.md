# Full reference advisor (Full level)

A complete C5S-AP 1.0 reference advisor at the **Full** level, written in standard-library Python with zero external dependencies. It advises on a fictitious workshop schedule builder called *Tiny Schedule* (`.tsched.json`).

It intentionally omits the optional `about` command (section 16) to demonstrate that an application can pass full C5S-AP 1.0 conformance without exposing `about` (while [minimal-advisor](../minimal-advisor/) demonstrates implementing it).

| Command | Level | What it demonstrates |
|---|---|---|
| `hello` | Core | `conformance: "full"`, `draft` versions, `limits`, `capabilities_hash`, `user_lang`, `ui_lang`, full `user_terms` |
| `guide [--topic t]` | Core | Method rules, golden rule, 3-failure rule, interface polish |
| `capabilities` | Core | Topics map (`structure`, `sessions`, `policies`) and `hash` |
| `explain <item...>` | Core | Verified cards (`rooms`, `session`, `conflict_policy`) |
| `search "<intent>"` | Full | Bilingual intent matching (EN and ES) |
| `can "<task>"` | Full | `yes`, `partial` (`in_gui: true`) and `no`, always with `alternative` when not `yes` |
| `draft format` / `draft example` | Full | Self-documented draft format and verified example drafts |
| `try --input <file> [--at <path>]` | Full | Side-effect-free validation of a fragment or full draft |
| `validate --input <file>` | Full | Returns all diagnostics with RFC 6901 JSON Pointers, `ask_user` (exit 5), rehearsal compilation, no echoed user values |
| `build --input <file> --out <folder> [--overwrite]` | Full | Deterministic atomic write, exit code 7 without `--overwrite`, `data.written` with `bytes` and `sha256` |
| `sample --input <file> [--out <folder>] [--limit n]` | Full | Preview marked `data.content.untrusted: true` |

## Run it

```
python examples/full-advisor/advisor.py hello --user-lang es-GT
python examples/full-advisor/advisor.py draft example --topic sessions --user-lang es
python examples/full-advisor/advisor.py can "export to pdf" --user-lang es --ui-lang en
```

## Test it

```
python examples/full-advisor/test_full_advisor.py
```

Runs card verification, the full [contract test](../../contract-test/) (both in-process and as a subprocess, including the `seeded_draft` confidentiality canary, `bad_draft`, `build`/`sample` writes and exit code 7), plus `ask_user` (exit 5) and byte-deterministic `build` checks. Python 3.10 or newer.

## License

MIT (see `LICENSE`).
