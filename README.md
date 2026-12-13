# C5S-AP · Coding5s Advisory Protocol

**An open protocol for three-party advisory sessions between users, AI agents and software.**

> *Versión en español: [README.es.md](README.es.md)*

AI agents usually learn a piece of software from a skill that works like a manual: everything the software can do, loaded into the agent's context. It goes stale, it spends attention, and it invites the agent to invent options that do not exist.

**C5S-AP flips that.** The skill teaches the *method*; the knowledge lives in the software, which answers the agent's questions with verified examples. And the agent does not only talk to the software: it helps the user ask for what they really need, shows them real options, and teaches them the tool while it works.

```mermaid
flowchart LR
  U["User<br/>decides"] <-- "user's language" --> I["Interpreter<br/>AI agent"]
  I <-- "C5S-AP (English, JSON)" --> A["Advisor<br/>console binary"]
  A -- "draft + sample" --> F[("Draft file")]
  F --> UI["Interface<br/>windows app"]
  F -.-> R["Runner<br/>optional"]
  U <--> UI
  U -.-> R
```

Roles and rules: [section 1 of the specification](spec/c5s-ap-1.0.md#1-roles).

## Why
- **The agent never invents:** everything in the result was confirmed by the software.
- **Always up to date:** the software answers with what the installed version can do.
- **Any agent:** command line with JSON, or MCP. Each agent only needs a thin wrapper.
- **The user's language:** the agent speaks the user's language and uses the exact interface terms the software supplies.
- **Confidential by design:** the software only reveals what its own interface lets the user do.

## Read
| Document | What it is |
|---|---|
| [Asking Skills](asking-skills.md) · [es](asking-skills.es.md) | The pattern: roles, the four jobs of the skill, the language contract, how to measure it |
| [C5S-AP 1.0 specification](spec/c5s-ap-1.0.md) · [es](spec/c5s-ap-1.0.es.md) | The protocol: envelope, commands, cards, errors, exit codes, confidentiality, conformance |
| [templates/](templates/) | Wrappers to copy: `SKILL.md`, `AGENTS.md`, MCP configuration, an `about` response |
| [schemas/1.0/](schemas/1.0/) | JSON Schemas (2020-12) of the envelope, errors, diagnostics, cards, `ask_user`, `hello`, `can` and written files, with examples and `check_schemas.py` |
| [examples/minimal-advisor/](examples/minimal-advisor/) | A complete Core-level advisor in about 180 lines of standard-library Python, for a fictitious unit converter |
| [contract-test/](contract-test/) | A generic contract test for any implementation (section 12 of the specification) |
| [ADOPTERS.md](ADOPTERS.md) | Who implements C5S-AP, and their error prefixes |
| [Council of advisors](extensions/council-of-advisors.md) · [es](extensions/council-of-advisors.es.md) · [schemas and examples](extensions/council/) | Draft 0.2, experimental, not part of 1.0: several specialist advisors with a lead advisor |

## The protocol at a glance
**General commands:** `hello`, `about`, `guide`, `capabilities`, `search`, `explain`, `can`, `try`, `validate`, `build`.

**Every response uses the same envelope,** as one ASCII-only JSON object, and every command accepts `--user-lang`:
```json
{"c5s_ap": "1.0", "app": {"name": "your-app-advisor", "version": "1.0.0"}, "command": "explain",
 "ok": true, "data": {"cards": []}, "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}}, "next": ["explain"], "elapsed_ms": 12}
```

**Conformance levels:** **Core** (`hello`, `about`, `guide`, `capabilities`, `explain`) → **Full** (+ `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example`) → **Full + MCP**.

## Implement it in your software
1. Add an advisor: a windowless console executable or mode. Start from the [minimal advisor](examples/minimal-advisor/).
2. Write the `capabilities` map and one `explain` card per configurable element, each with an example that runs in your tests.
3. Define a text draft format, with `validate` and `build`.
4. Write `guide`: the method for agents and the conversation rules for your users.
5. Pass the [contract test](contract-test/) (it validates against the [schemas](schemas/1.0/)) and your confidentiality checks.
6. Publish thin wrappers from [templates/](templates/), and add yourself to [ADOPTERS.md](ADOPTERS.md).

Details in [section 15 of the specification](spec/c5s-ap-1.0.md#15-adopting-it-in-any-software).

## Status
Version 1.0 (December 2026), corrected after an external technical review and before its archived release. First implementation: the Coding5s suite (Ixim, K'awex, K'inClass and xlsFlow), in progress. It includes JSON Schemas, a minimal advisor and a reusable contract test.

## Cite
See [CITATION.cff](CITATION.cff).

> Barrios, W. (2026). *C5S-AP: Coding5s Advisory Protocol* (v1.0). Coding5s. https://github.com/WilfredoBarrios/c5s-ap

## License
- Specification and documents: **CC BY 4.0**.
- Schemas in [schemas/](schemas/), templates in [templates/](templates/), the minimal advisor in [examples/](examples/) and the contract test in [contract-test/](contract-test/): **MIT**, so you can use them in any project.

Created by **Wilfredo Barrios** · Coding5s, Guatemala · [software.coding5s.com](https://software.coding5s.com)
