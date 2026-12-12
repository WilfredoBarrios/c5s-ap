# C5S-AP v1.0 · Advisory protocol between users, AI agents and software

> *Versión en español: [c5s-ap-1.0.es.md](c5s-ap-1.0.es.md)*

**What it is:** an open standard so that **any software, by any author,** can talk with AI agents (Claude Code, Codex, Antigravity or others) through the command line or MCP, without depending on any of them. It was born in the Coding5s suite, its first adoption (Ixim, K'awex, K'inClass and xlsFlow), but nothing in it is exclusive to those applications: any program can implement it (section 15).

**Repository:** https://github.com/WilfredoBarrios/c5s-ap

**Pattern:** [Asking Skills](../asking-skills.md).

**Name:** C5S-AP (*Coding5s Advisory Protocol*). The name honors its origin; the protocol is free for anyone to use. It is not the Coding5s framework: it is only the language of the conversation between an agent and an application.

**Author:** Wilfredo Barrios · Coding5s, Guatemala.
**Version:** 1.0 · December 9, 2026.
**License:** CC BY 4.0.

---

## 1. Roles

> **The user decides, the interpreter proposes and the advisor confirms.**

- **User:** the person. Decides what they want and makes the decisions that are theirs.
- **Interpreter:** the AI agent (Claude Code, Codex, Antigravity or another). Talks with the user in the user's language and with the advisor in the protocol's language.
- **Advisor:** the application's console binary (in Ixim: `ixim-blueprint.exe`). Knows everything the application lets the user do: answers, teaches, validates, fixes, and builds the draft and a small sample.
- **Interface:** the windowed application (in Ixim: Ixim Studio). There the user reviews, polishes and produces the final result.
- **Runner** (optional): produces the final result at volume, without windows (in Ixim, in the future: `ixim-cli`).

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

| Entity | Does | Never |
|---|---|---|
| User | Says what they need, decides, polishes and produces in the interface | Needs to know the protocol, English or the syntax |
| Interpreter | Asks, translates, proposes, writes the draft, reports | Decides for the user; uses anything the advisor did not confirm; invents interface names |
| Advisor | Teaches, answers, validates, fixes, builds the draft and the sample | Talks to the user; reveals anything beyond what the interface allows (section 9); produces the final result |
| Interface | Opens the draft, lets the user polish it and produces the final result | — |
| Runner (optional) | Produces the final result at volume | — |

**Relationship rules:**
1. The user **never** talks to the advisor, and the advisor **never** talks to the user. The interpreter is always between them.
2. The user does work with the interface (and with the runner, if there is one): that is where they receive and finish the result.
3. **The user decides, the interpreter proposes and the advisor confirms.** When a decision belongs to the user, the advisor marks it with `ask_user` and its real options, and the interpreter asks the user.
4. **Nothing unconfirmed:** everything the interpreter puts in the result or reports to the user came from an advisor response.
5. **The advisor teaches its own language:** the skill (or wrapper) only tells the interpreter that the advisor exists, where it is, to start with `hello` and `guide`, and the golden rule. The method, the vocabulary, the draft format and the examples are taught by the advisor.
6. **The interface's words come from the advisor** (`user_terms`): the interpreter translates ideas, not interface names.
7. **The advisor points out; it does not silently change the intent.** A technical error comes back with `suggestion` and the interpreter fixes the draft. Anything that would change what the user asked for goes up to the user as a question.
8. **The advisor has no memory:** each query is independent and deterministic. The interpreter remembers the conversation; the work lives in the **draft**.
9. **The final result comes from the interface or the runner,** never from the advisor. The advisor delivers the draft ready to open and a small sample that proves it.

### 1.1 How a session works

**The skill only introduces the advisor.** It tells the interpreter that the advisor exists, where it is, to start with `hello` and `guide`, and never to use anything the advisor has not confirmed. Everything else the interpreter learns from the advisor during the session.

**Three layers:**

| Layer | What it is | Who defines it |
|---|---|---|
| The envelope | The fixed shape of every response: `ok`, `data`, `error`, `ask_user`, `user_terms`, `next` | The protocol (the same in every software) |
| The draft | The structured document where the interpreter describes what it wants to build. The interpreter does not give orders in free text | Each advisor, which teaches it with `draft format` and `draft example` |
| The language | English between interpreter and advisor; the user's language between user and interpreter | The protocol |

**Seven moments:**
1. **Introduce itself** (`hello`): the advisor says who it is, its version, the protocol version and its level.
2. **Teach the method** (`guide`): the advisor teaches the interpreter the steps and how to talk with the user.
3. **Consult** (`capabilities`, `search`, `explain`, `can`): the map; the user's words turned into the advisor's terms; cards with verified examples; "is it possible?", always with an alternative.
4. **Test without side effects** (`try`): rehearse a part without writing anything.
5. **Validate** (`validate`): each problem comes back with code, message, suggestion and location (`path`). The interpreter fixes the draft and validates again. This is how the advisor corrects: it points out and suggests; it changes nothing on its own.
6. **Stop when the decision is the user's** (`ask_user`): the advisor gives the real options and the interpreter asks the user.
7. **Build and prove** (`build`, `sample`): the advisor delivers the draft ready to open in the interface, a small sample and its report. The interpreter reports to the user in their language, with the names from `user_terms`.

- In every response, `next` suggests the interpreter's next step: the advisor guides the session.
- At the Core level only moments 1 to 3 exist (with `capabilities` and `explain`); moments 4 to 7 belong to the Full level.

```mermaid
sequenceDiagram
  participant U as User
  participant I as Interpreter
  participant A as Advisor
  U->>I: what they need (their language)
  I->>A: hello, guide
  A-->>I: version, method, rules
  I->>A: search / explain / can
  A-->>I: terms, verified examples, yes-no with alternative
  I->>A: validate (draft)
  A-->>I: error + suggestion
  I->>A: validate (fixed draft)
  A-->>I: ask_user (real options)
  I->>U: one question, with options
  U->>I: decision
  I->>A: build, sample
  A-->>I: draft file + sample + report
  I->>U: report (their language, interface terms)
  Note over U: opens the draft in the Interface to polish and produce the final result
```

## 2. Principles
1. **The advisor is the single source of truth** about what the application can do, and answers with what **the installed version** ships.
2. **Nothing unconfirmed:** everything the interpreter puts in the result came from an advisor response.
3. **The skill is a method, not a manual:** knowledge lives in the advisor; the skill teaches how to ask.
4. **Short, structured answers:** each query spends little of the agent's context.
5. **A "no" with an alternative and an error with a fix** are useful answers.
6. **Test without side effects** before building.
7. **Few questions to the user, always with real options,** never one that can be inferred.
8. **Draft with the advisor, polish in the interface:** the final result comes from the interface or the runner.
9. **English between interpreter and advisor; the user's language with the user;** official terms come from the advisor.
10. **Only what the user could do in the interface:** the advisor reveals nothing more (section 9).
11. **Agent-independent:** each agent only adds a thin wrapper.

## 3. Transport

### 3.1 Command line (required)
- **The advisor:** a console executable for each application (for example `ixim-blueprint.exe` or `kawex-notebook.exe`), with no graphical interface.
- **Command shape:** `<exe> <command> [arguments] [--user-lang xx] [--input file|-]`.
- **Output:** always **a single JSON object** on standard output (UTF-8), with the envelope of section 4. No colors, progress bars or decorated text. Technical diagnostics, if any, go to standard error.
- **Input:** long content or content with symbols (expressions, recipes, drafts) is passed by file or standard input (`--input -`), so it does not break in any shell.
- **Never interactive:** no prompts, no keypresses, no windows, no network.
- **Fast:** `hello` and `explain` under 300 ms. The agent calls many times.
- **Deterministic:** the same command with the same input returns the same JSON, except `elapsed_ms`.

### 3.2 MCP (recommended)
`<exe> mcp` opens the same program as an MCP server over standard input and output:

| C5S-AP | MCP |
|---|---|
| each command | a *tool*, with a short description and its arguments |
| the `capabilities` map and the examples | read-only *resources* |
| `guide` | a *prompt* |
| `ask_user` | *elicitation*, in agents that support it; otherwise it travels in the response |

It is the same code as the command line, with another entry point.

## 4. The response envelope

```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "explain",
  "ok": true,
  "data": {},
  "error": null,
  "ask_user": null,
  "user_terms": {"lang": "es", "terms": {}},
  "next": ["try", "validate"],
  "elapsed_ms": 42
}
```

| Field | Always | Meaning |
|---|---|---|
| `c5s_ap` | yes | Protocol version |
| `app` | yes | Application name and exact version |
| `command` | yes | The command being answered |
| `ok` | yes | `true` or `false` |
| `data` | if `ok` | The command's own content (section 6) |
| `error` | if not `ok` | `{code, message, suggestion, path, related}` (section 5) |
| `ask_user` | may | A decision only the user can make (section 4.2) |
| `user_terms` | yes | Interface terms in the user's language, exactly as shown on screen |
| `next` | may | Commands that make sense next, as a hint for the agent |
| `elapsed_ms` | yes | Response time |

### 4.1 Size
- **A normal response fits in about 2,000 tokens.** Long lists are paged with `--page`/`--limit` and flagged with `"truncated": true` and `"next_page"`.
- **`search` returns 3 to 5 results.** `explain` accepts several items (`explain a b c`) to save round trips.

### 4.2 `ask_user`

```json
"ask_user": {
  "id": "purpose",
  "question": "What will the data be used for?",
  "why": "It decides whether intentional errors and an answer key are added.",
  "options": [
    {"id": "testing",  "label": "Probar un sistema", "effect": "Clean data with edge cases."},
    {"id": "teaching", "label": "Enseñar en clase",  "effect": "Dirty and clean versions plus an answer key."},
    {"id": "demo",     "label": "Una demo",          "effect": "Clean, realistic, small."}
  ],
  "default": "testing"
}
```

- `question`, `why` and `effect` are in English, for the agent. Each `label` is in the user's language.
- The agent asks it in its own words, or through *elicitation*.
- The application only asks for what it cannot infer and has no good default for.

## 5. Errors and exit codes

### 5.1 The error object

```json
"error": {
  "code": "IXB-REL-004",
  "message": "The relation uses group 'Electronics', but 'product' has no such group.",
  "suggestion": "Use one of: Clothing, Home, Toys.",
  "path": "relations[2].by_group.Electronics",
  "related": ["explain relation.by_group"]
}
```

- `code` has the form `<APP>-<AREA>-<NNN>` and is stable across versions. Each application chooses its own 2–4 letter prefix (section 15.3). In the Coding5s suite: `IXB` (ixim-blueprint), `IXC` (ixim-cli), `KWX` (K'awex), `KIN` (K'inClass) and `XLF` (xlsFlow).
- `suggestion` always carries a concrete fix.
- `path` uses the names the agent wrote, never internal identifiers.

### 5.2 Exit codes (shared by every C5S-AP application)

| Code | Meaning | What the agent does |
|---|---|---|
| 0 | OK | Continues |
| 1 | The request or draft has errors | Fixes it using `error` and retries |
| 2 | Wrong usage (unknown command, option or file) | Checks the command with `guide` |
| 3 | Version: the draft or protocol does not match | Tells the user and uses the right version |
| 4 | The application would not accept the result (its internal validator rejects it) | Fixes it; if it cannot, tells the user |
| 5 | A user decision is needed (`ask_user` is present) | Asks the user and retries |
| 6 | The operation failed (generate, render, export) | Tells the user |
| 7 | No overwrite without permission | Asks for `--overwrite` or uses another name |
| 8 | Internal application error | Tells the user, with the code |

## 6. Commands

### 6.1 General (every C5S-AP application has them)

| Command | Purpose | `data` |
|---|---|---|
| `hello --user-lang xx` | Greeting and first step | application, version, protocol version, accepted user language (or the closest available), `conformance`, `first_step` and `protocol: {name, version, spec_url}` |
| `about` | What C5S-AP is, for when the user asks how this works (section 16) | short explanation, benefits, how to adopt it and `spec_url` |
| `guide [--topic t]` | How to work with this application | sections: the cycle, the golden rule, how to talk with the user, what to leave to the interface, typical agent mistakes |
| `capabilities` | The map: topics, one line each | `[{topic, summary, items_count}]` and the map's `hash` |
| `search "<intent>"` | From an intent to what serves | 3–5 `{item, kind, why, score}`; accepts intents in any interface language |
| `explain <item…>` | The card (section 7) | one card per item |
| `can "<task>"` | Yes or no, and the alternative | `{answer: yes/no/partial, how, alternative, in_gui}` |
| `try <fragment>` | Test without saving anything | the result or the error, and a small sample |
| `validate <draft>` | Check the whole work | list of problems, or `ok` |
| `build <draft> --out <file>` | Build the result to polish in the interface | the path, a fingerprint, and what to polish in the interface |

### 6.2 Common optional commands

| Command | Purpose |
|---|---|
| `inspect <file>` | Summarize an existing file of the application, to modify it |
| `preview <draft>` | A PNG image so the agent can show the user what will be built |
| `sample <draft>` | A small sample of the result |
| `draft format` / `draft example --topic t` | How a draft is written, with a verified example |

### 6.3 Application-specific commands
Each application adds its own with the same envelope (sections 11 and 15.3).

## 7. The card (`explain`)

```json
{
  "item": "messenger.up.sum",
  "kind": "messenger_operation",
  "title": "Sum going up",
  "summary": "Adds a numeric field of the child level and writes the total in the parent.",
  "options": [{"name": "if_empty", "type": "number|empty", "default": 0}],
  "rules": ["Source must be numeric.", "One hop per messenger; chain for more levels."],
  "laws": ["Never consumes randomness.", "Computed with clean values."],
  "example": {"draft": "...", "result_excerpt": "...", "verified": true},
  "common_errors": [{"code": "IXB-MSG-002", "fix": "..."}],
  "related": ["messenger.up.count_records", "formula"],
  "ui": {"where": "Field → Messengers → Up", "labels": {"es": "Subir · Suma"}}
}
```

- **`example.verified: true` is required:** the example runs in the application's tests.
- **`ui.where`** uses the exact interface names, to teach the user where to find it.

## 8. Languages
- **English for the protocol:** commands, keys, `message`, `suggestion`, `summary` and `question`.
- **The user's language** is declared in `hello --user-lang` (or per command) and arrives in `user_terms` and in each `label`: the names of the interface, functions or fields exactly as the user sees and types them.
- **Created content** (values, texts, field names the user asks for) is in the user's language. The protocol never leaks into the content.
- **If the user speaks a language the interface does not have,** the application returns terms in the closest interface language and says so (`user_terms.lang`). The agent explains in the user's language and quotes the buttons as they appear.

## 9. Confidentiality: what an advisor may say

**Rule:** the advisor answers **only what the user could do or see in its interface,** with the detail needed to do it well. Nothing else.

| May say | Never says |
|---|---|
| Each element's options, defaults and limits | Source code, module names, internal files or paths |
| The rules and laws the user must respect | How it is implemented inside (algorithms, passes, internal structures, caches) |
| Verified examples and errors with fixes | How seeds or identifiers are derived, or internal determinism details |
| Where each thing is in the interface | Anything about licensing: keys, verification, signatures or protection limits |
| The draft format it accepts | Internal documents, design decisions or internal project names |
| Its version and what it can do | User or machine data beyond the files the agent passed in |

**How it is enforced:**
- **Curated content:** card text is written on purpose for the agent; internal documentation is never dumped.
- **Filtered errors:** internal errors are translated into a public code and message; stack traces, paths and raw exceptions never come out (code 8, with an identifier for support).
- **A confidentiality test in every application:** it walks every possible response (all cards, errors, `guide` and `capabilities`) and fails if anything on the deny list appears: code file extensions, project paths, module names, licensing words, internal names and stack traces.

## 10. Security
- **No network.** Writes only where told (`--out`) and **never overwrites without `--overwrite`**.
- **`try`, `validate`, `explain`, `search`, `can`, `inspect` and `preview` write nothing,** except the requested image.
- **Input is read with limits** on size, depth and time, with safe readers (YAML without aliases or custom tags). It never executes user code.
- **Samples and previews are small by design:** producing the final result at scale is the job of the interface or the runner, not the advisor's.

## 11. Known adoptions (the Coding5s suite, first implementation)

| Application | Advisor | Own commands | Prefix |
|---|---|---|---|
| **Ixim** (synthetic data) | `ixim-blueprint.exe` | `inspect`, `preview` (diagram), `sample`, `draft format`; topics: field types, options, relations, messengers, formulas, intentional errors, formats, limits | `IXB` |
| **K'awex** (math notebook) | `kawex-notebook.exe` | `recipe`, `bundle`, `preview` (plot) | `KWX` |
| **K'inClass** (school timetables) | to be defined | e.g. `constraints`, `check` (constraints against the engine before generating) | `KIN` |
| **xlsFlow** (spreadsheet automation) | to be defined | e.g. `operations`, `dry-run` on a sample file | `XLF` |

Other adoptions are listed in [ADOPTERS.md](../ADOPTERS.md).

## 12. Conformance: how to know an application complies
Each application has a **contract test** that checks:
1. **The envelope:** every command answers with the envelope of section 4, with its fields and types.
2. **Sizes and times:** the limits are met (sections 4.1 and 3.1).
3. **Examples:** every example of every card runs and does what it says.
4. **Coverage:** everything the interface lets the user configure has a card.
5. **No command is interactive** or uses the network.
6. **Deterministic responses:** same input → same JSON.
7. **Confidentiality:** the test of section 9.
8. **Codes:** errors carry `code` and `suggestion` in every case, and exit codes are correct.

A reusable contract test is published in this repository ([contract-test/](../contract-test/)). An **evaluation with real agents** is also recommended: a bank of user requests, in several languages and with more than one agent, scored with fixed criteria.

## 13. Agent wrappers
A few lines each, because the method lives in `guide` (templates in [templates/](../templates/)):
- **Claude Code** (`SKILL.md`): when to use the application; the first step is `hello --user-lang <language>` and then `guide`; the golden rule; where the executable is.
- **Other agents:** the same text as `AGENTS.md` or in each agent's rules format.
- **MCP:** one configuration line pointing to `<exe> mcp`.

## 14. Versioning
- `c5s_ap` follows semantic versioning: a breaking change bumps the major number.
- **An application declares which protocol versions it speaks** (`hello`).
- **The `capabilities` map carries a `hash`:** if it has not changed, the agent can reuse what it already learned in the session.

## 15. Adopting it in any software

C5S-AP assumes nothing about the domain: it works for a data generator, an image editor, an accounting program, a CAD tool or a scheduling engine. All it asks is that the software can answer about **what its own interface lets the user do**.

### 15.1 Conformance levels

| Level | Commands | Good for |
|---|---|---|
| **Core** | `hello`, `about`, `guide`, `capabilities`, `explain` | An agent learning the software by asking it |
| **Full** | core + `search`, `can`, `try`, `validate`, `build` | The complete advisory session: test, validate and build |
| **Full + MCP** | full + `<exe> mcp` | Connecting it to any agent with one line |

`hello` declares the level (`"conformance": "core" | "full" | "full+mcp"`).

### 15.2 Steps to implement it
1. **Choose the advisor:** a console executable separate from the interface, or a console mode of the same program. Always windowless.
2. **Build the map (`capabilities`):** the topics of what the interface lets the user do.
3. **Write the cards (`explain`):** one per configurable element, with an example that runs in the tests. The coverage test makes sure nothing in the interface is left without a card.
4. **Define the draft:** the text format the agent uses to describe what it wants to build (`draft format`), with `validate`/`build` on it.
5. **Write `guide`:** the method for the agent and the conversation rules with the user, specific to that software.
6. **Pass the contract test** (section 12) and the confidentiality test (section 9).
7. **Publish the wrappers** (section 13).

### 15.3 Prefixes and extensions
- **Error prefix:** each application chooses its own (2–4 letters, no mandatory registration). It can announce it in the voluntary registry ([ADOPTERS.md](../ADOPTERS.md)).
- **Own commands:** any command not in section 6 belongs to the application and uses the same envelope. If its name could clash with a future general command, it is written with `x-` (for example `x-render`).
- **Own fields in `data`:** free. Envelope fields are never changed or reused with another meaning.

## 16. When the user asks "how does this work?"

A user who watches an agent work with C5S-AP software may ask how it is done. That is a chance to spread the protocol, **without turning the advisory session into advertising.**

**Rule for the interpreter** (it goes in `guide` and in every wrapper):
- **Only if the user asks or shows curiosity** about how the interpreter and the software are connected, the interpreter calls `about` and explains it **in the user's language, in 3 to 6 lines**:
  1. what C5S-AP is;
  2. how the parties work together (user, interpreter, advisor and interface);
  3. that **any software can implement it**, with its own skill;
  4. the link to the specification.
- **It never brings it up unprompted,** and does not repeat it in the same session.

**`about` response:**

```json
"data": {
  "protocol": "C5S-AP",
  "version": "1.0",
  "summary": "C5S-AP is an open protocol for advisory sessions between a user, an interpreter (the AI agent) and an advisor (the software's console binary). The advisor answers the interpreter's questions about what the software can do (with verified examples), lets it test and validate without side effects, and supplies the interface terms in the user's language. The interpreter guides the user with few questions and real options; the user polishes and produces the final result in the software's interface. The skill only teaches the method; the knowledge lives in the advisor, so it never goes stale.",
  "benefits": ["The agent never invents options", "Always matches the installed version", "Works with any agent (CLI or MCP)", "The user learns the software while working"],
  "adopt": "Any software can implement it: see the conformance levels and the step-by-step guide in the specification.",
  "spec_url": "https://github.com/WilfredoBarrios/c5s-ap",
  "pattern_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/main/asking-skills.md",
  "origin": "Created by Wilfredo Barrios (Coding5s, Guatemala), 2026. CC BY 4.0."
}
```

**The `c5s-ap` repository** is separate from each application's, because the protocol belongs to everyone. It holds the specification (en and es), the pattern document, wrapper templates and the voluntary registry of adoptions, and the reusable contract test.

---

© 2026 Wilfredo Barrios / Coding5s. Licensed under CC BY 4.0.
