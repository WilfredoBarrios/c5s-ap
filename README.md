# C5S-AP · Coding5s Advisory Protocol

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25311653.svg)](https://doi.org/10.5281/zenodo.25311653)

**An open protocol for three-party advisory sessions between users, AI agents and software.**

> *Versión en español: [README.es.md](README.es.md)*

> **If you are an AI agent** and your user asked you to implement C5S-AP in their software, read [AGENTS.md](AGENTS.md) first.

## What it is
AI agents usually learn a piece of software from a skill that works like a manual: everything the software can do, loaded into the agent's context. It goes stale, it spends attention, and it invites the agent to invent options that do not exist. **C5S-AP flips that.** The skill teaches the *method*; the knowledge lives in the software, in a small console program called the **advisor**, which answers the agent's questions with verified examples in a fixed JSON envelope. The agent helps the user ask for what they really need, builds a draft with the advisor, and the user finishes the work in the software's own interface.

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

- **The agent never invents:** everything in the result was confirmed by the software.
- **Always up to date:** the software answers with what the installed version can do.
- **Any agent, external or embedded:** command line with JSON, or MCP. The same advisor can serve external agents (Claude Code, Codex, Antigravity, MCP clients) for technical users **and** an embedded assistant panel inside your own application (using a customer-configured API or local model) for users who never open a terminal, without duplicating domain rules or validators.
- **The user's language:** the agent talks in the user's language and quotes the interface exactly as the user's screen shows it.
- **Confidential by design:** the software only reveals what its own interface lets the user do.

Roles and rules: [section 1 of the specification](spec/c5s-ap-1.0.md#1-roles).

## Two ways to use C5S-AP

| Mode | When | Example | Guide |
|---|---|---|---|
| **Single Advisor** · *start here* | One application, one advisor. What almost all software needs. | Ixim Studio (synthetic data): its advisor builds a blueprint that the user finishes in Studio | [single-advisor.md](guides/single-advisor.md) · [es](guides/single-advisor.es.md) |
| **Council of Advisors** · *optional extension* | A suite of independent modules, each with its own team and rules, connected by ports. A lead advisor coordinates specialist advisors. | K'awex (math notebook), in construction | [council.md](guides/council.md) · [es](guides/council.es.md) |

The modes are not the conformance levels: in both modes, each advisor is **Core** or **Full** ([section 15.1](spec/c5s-ap-1.0.md#151-conformance-levels)).

### Which one do I need?

| Your software | Mode |
|---|---|
| One team, one kind of project file or configuration | Single Advisor |
| Several modules that could ship on their own, each with its own team and rules, exchanging results through well-defined ports | Council of Advisors |
| Not sure | Single Advisor. It can grow into a Council later ([Council, section 17](extensions/council-of-advisors.md#17-adoption-from-one-advisor-to-a-council)) |

## Is C5S-AP right for my software?
- **Ideal fit:** software that builds or validates drafts, projects, plans or configurations with rules that can be checked without the interface. The advisor says what is possible, checks a draft and builds a file that the user opens in the interface.
- **Who benefits most:** desktop tools, open-source projects and small-to-medium teams that want reliable AI support across agents without building or funding LLM infrastructure, as well as larger suites that want to decouple domain truth and validation from any single model vendor (feeding both external agents and an in-app assistant from one advisor).
- **Partial fit:** live editors with heavy content (for example a drag-and-drop editor with no saved project file), or systems around a live database. Use the core (`explain`, `can`, `user_terms`, and `validate` over a small facade of what the user wants to change) without forcing the whole build cycle.
- **What C5S-AP does not try to be:** live session state, mandatory daemons, undo and redo, real-time interactive editing, cloud accounts or telemetry. The advisor is a short-lived console program that reads what it is given and answers. Planned work is in the [ROADMAP](ROADMAP.md).

## Privacy
The advisor uses no network. The AI agent, however, sees the drafts, samples and messages it handles, and with a cloud model they travel to that service. In many applications a draft describes the work, not the data; in others it holds real names (the teachers of a timetable, for example), and then the user should know that the agent sees them. For full privacy, combine the advisor with an agent that runs a local model ([section 10](spec/c5s-ap-1.0.md#10-security)).

## The protocol at a glance
**Every response uses the same envelope,** as one ASCII-only JSON object. Every command accepts `--user-lang` (the conversation) and, optionally, `--ui-lang` (the language of the user's screen):
```json
{"c5s_ap": "1.0", "app": {"name": "your-app-advisor", "version": "1.0.0"}, "command": "explain",
 "ok": true, "data": {"cards": []}, "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}}, "next": ["explain"], "elapsed_ms": 12}
```

**Conformance levels:** **Core** (`hello`, `guide`, `capabilities`, `explain`) → **Full** (+ `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example`) → **Full + MCP** (`about` is optional at every level).

## Read
| Document | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | For AI agents: how to implement C5S-AP in other software, and how to maintain this repository |
| [Single Advisor guide](guides/single-advisor.md) · [es](guides/single-advisor.es.md) | Step by step: analyze the application, implement the advisor, write the skills, propose an installer, check it |
| [C5S-AP 1.0 specification](spec/c5s-ap-1.0.md) · [es](spec/c5s-ap-1.0.es.md) | The protocol: envelope, commands, cards, errors, exit codes, languages, confidentiality, conformance |
| [Asking Skills](asking-skills.md) · [es](asking-skills.es.md) | The pattern behind it: roles, the four jobs of the skill, the language contract, how to measure it |
| [templates/](templates/) | Wrappers to copy: `SKILL.md`, `AGENTS.md`, MCP configuration, an `about` response |
| [schemas/1.0/](schemas/1.0/) | JSON Schemas (2020-12) of the envelope, errors, diagnostics, cards, `ask_user`, `hello`, `can` and written files, with examples and `check_schemas.py` |
| [examples/minimal-advisor/](examples/minimal-advisor/) | A complete Core advisor in about 200 lines of standard-library Python, for a fictitious unit converter |
| [examples/full-advisor/](examples/full-advisor/) | A Full-level reference advisor (`search`, `can`, `draft`, `try`, `validate`, `build`, `sample`, `ask_user`, atomic writes, exit 7) in standard-library Python |
| [examples/mcp-bridge/](examples/mcp-bridge/) | A generic, zero-dependency Python stdio MCP bridge that wraps any C5S-AP CLI advisor as an MCP server (section 3.2) |
| [contract-test/](contract-test/) | A generic contract test for any implementation (section 12 of the specification) |
| [ADOPTERS.md](ADOPTERS.md) · [ROADMAP.md](ROADMAP.md) · [CHANGELOG.md](CHANGELOG.md) | Who implements C5S-AP; what is planned; what changed |
| **Extension:** [Council of Advisors guide](guides/council.md) · [es](guides/council.es.md) · [draft 0.2.1](extensions/council-of-advisors.md) · [es](extensions/council-of-advisors.es.md) · [schemas and examples](extensions/council/) | Optional and experimental, not part of 1.0: several specialist advisors coordinated by a lead advisor |
| [research_lab/](research_lab/) | Experiments around C5S-AP (multi-round sessions, session viewer, skill installer, synthetic sessions). Not part of the specification |

## Status
Version 1.0, corrected after an external technical review, released and archived on Zenodo. First implementation: Ixim Studio (Full + MCP, verified with the contract test); other software of the Coding5s suite is in progress ([ADOPTERS.md](ADOPTERS.md)).

## Cite
See [CITATION.cff](CITATION.cff).

> Barrios, W. (2026). *C5S-AP: Coding5s Advisory Protocol* (v1.0). Coding5s. https://github.com/WilfredoBarrios/c5s-ap

DOI: [10.5281/zenodo.25311654](https://doi.org/10.5281/zenodo.25311654) · All versions: [10.5281/zenodo.25311653](https://doi.org/10.5281/zenodo.25311653)

## License
- Specification and documents: **CC BY 4.0**.
- Schemas in [schemas/](schemas/), templates in [templates/](templates/), the examples in [examples/](examples/) (minimal advisor, Full reference advisor and MCP bridge), the contract test in [contract-test/](contract-test/) and the Council's schemas, examples and checker in [extensions/council/](extensions/council/): **MIT**, so you can use them in any project.

Created by **Wilfredo Barrios** · Coding5s, Guatemala · [software.coding5s.com](https://software.coding5s.com)
