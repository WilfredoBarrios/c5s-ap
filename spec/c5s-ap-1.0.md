# C5S-AP v1.0 · Advisory protocol between users, AI agents and software

> *Versión en español: [c5s-ap-1.0.es.md](c5s-ap-1.0.es.md)*

**What it is:** an open standard so that **any software, by any author,** can talk with AI agents (Claude Code, Codex, Antigravity or others) through the command line or MCP, without depending on any of them. It was born in the Coding5s suite, its first adoption, but nothing in it is exclusive to those applications: any program can implement it (section 15).

**Repository:** https://github.com/WilfredoBarrios/c5s-ap

**Pattern:** [Asking Skills](../asking-skills.md).

**Name:** C5S-AP (*Coding5s Advisory Protocol*). The name honors its origin; the protocol is free for anyone to use. It is not the Coding5s framework: it is only the language of the conversation between an agent and an application.

**Author:** Wilfredo Barrios · Coding5s, Guatemala.
**Version:** 1.0 · December 16, 2026.
**License:** CC BY 4.0. Schemas, templates, the minimal advisor and the contract test: MIT.

**Machine-readable parts:** JSON Schemas in [schemas/1.0/](../schemas/1.0/), a minimal advisor in [examples/minimal-advisor/](../examples/minimal-advisor/) and the contract test in [contract-test/](../contract-test/).

---

## 0. Terminology

- The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY** and **OPTIONAL** are to be interpreted as described in BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119), [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) when, and only when, they appear in capitals, as shown here.
- The Spanish version uses **DEBE**, **NO DEBE**, **DEBERÍA**, **NO DEBERÍA** and **PUEDE** with exactly the same meaning (MUST, MUST NOT, SHOULD, SHOULD NOT and MAY).
- Every example is marked **Non-normative example**. Examples illustrate; when an example and the text disagree, the text wins. Examples that mention a real application only show one way to apply the rules.
- Annex B is non-normative. Everything else is normative unless it says otherwise.
- **Draft:** the structured document in which the interpreter describes what it wants to build (section 1.1).
- **JSON Pointer:** a path into a JSON document as defined in [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901), for example `/relations/2/by_group/Electronics`.
- **Language tag:** a [BCP 47](https://www.rfc-editor.org/info/bcp47) tag, for example `es`, `es-GT` or `pt-BR`.
- **Warm:** a call made after the advisor has already run at least once on the same machine, so the operating system has its files in cache.

## 1. Roles

> **The user decides, the interpreter proposes and the advisor confirms.**

- **User:** the person. Decides what they want and makes the decisions that are theirs.
- **Interpreter:** the AI agent that mediates between user and advisor. It is channel-agnostic: it can be an **external agent** (Claude Code, Codex, Antigravity, an MCP client or a local-model agent) **or an embedded assistant built into the application itself** (connected to a user-configured API or a local model) calling the same advisor binary. It talks with the user in the user's language and with the advisor in the protocol's language.
- **Advisor:** the application's console binary (non-normative example: `ixim-blueprint.exe`). Knows everything the application lets the user do: answers, teaches, validates, fixes, and builds the draft and a small sample.
- **Interface:** the windowed application (non-normative example: Ixim Studio). There the user reviews, polishes and produces the final result.
- **Runner** (optional): produces the final result at volume, without windows.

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
1. The advisor **MUST NOT** address the user, and the user never needs to talk to the advisor. The interpreter is always between them.
2. The user works with the interface (and with the runner, if there is one): that is where they receive and finish the result.
3. **The user decides, the interpreter proposes and the advisor confirms.** When a decision belongs to the user, the advisor **MUST** mark it with `ask_user` and its real options (section 4.2), and the interpreter **MUST** ask the user.
4. **Nothing unconfirmed:** the interpreter **MUST NOT** put in the result, or report to the user, any option, rule or syntax that did not come from an advisor response.
5. **The advisor teaches its own language:** the wrapper only tells the interpreter that the advisor exists, where it is, how to start and the golden rule (section 13). The method, the vocabulary, the draft format and the examples **MUST** come from the advisor.
6. **The interface's words come from the advisor** (`user_terms`, section 4.4): the interpreter translates ideas, not interface names.
7. **The advisor points out; it does not silently change the intent.** The advisor **MUST NOT** change the draft on its own. A technical error comes back with `suggestion` and the interpreter fixes the draft. Anything that would change what the user asked for **MUST** go up to the user as a question.
8. **The advisor has no memory:** each call **MUST** be independent and deterministic. The interpreter remembers the conversation; the work lives in the **draft**.
9. **The final result comes from the interface or the runner,** never from the advisor. The advisor delivers the draft ready to open and a small sample that proves it.

### 1.1 How a session works

**The wrapper only introduces the advisor.** It tells the interpreter that the advisor exists, where it is, to start with `hello` and `guide`, and never to use anything the advisor has not confirmed. Everything else the interpreter learns from the advisor during the session.

**Three layers:**

| Layer | What it is | Who defines it |
|---|---|---|
| The envelope | The fixed shape of every response: `ok`, `data`, `error`, `ask_user`, `diagnostics`, `user_terms`, `next` | The protocol (the same in every software) |
| The draft | The structured document where the interpreter describes what it wants to build. The interpreter does not give orders in free text | Each advisor, which teaches it with `draft format` and `draft example` |
| The language | English between interpreter and advisor; the user's language between user and interpreter | The protocol |

**Seven moments:**
1. **Introduce itself** (`hello`): the advisor says who it is, its version, the protocol versions it speaks, its level, its limits and the full dictionary of interface terms.
2. **Teach the method** (`guide`): the advisor teaches the interpreter the steps and how to talk with the user.
3. **Consult** (`capabilities`, `search`, `explain`, `can`): the map; the user's words turned into the advisor's terms; cards with verified examples; "is it possible?", always with an alternative.
4. **Test without side effects** (`try`): rehearse a part without writing anything.
5. **Validate** (`validate`): each problem comes back with code, message, suggestion and location (`path`). The interpreter fixes the draft and validates again. This is how the advisor corrects: it points out and suggests; it changes nothing on its own.
6. **Stop when the decision is the user's** (`ask_user`): the advisor gives the real options and the interpreter asks the user.
7. **Build and prove** (`build`, `sample`): the advisor delivers the draft ready to open in the interface, a small sample and its report. The interpreter reports to the user in their language, with the names from `user_terms`.

- In every response, `next` suggests the interpreter's next step (section 4.3): the advisor guides the session.
- At the Core level only moments 1 to 3 exist (with `capabilities` and `explain`); moments 4 to 7 belong to the Full level.

```mermaid
sequenceDiagram
  participant U as User
  participant I as Interpreter
  participant A as Advisor
  U->>I: what they need (their language)
  I->>A: hello --user-lang, guide --user-lang
  A-->>I: version, method, rules, terms
  I->>A: search / explain / can (--user-lang)
  A-->>I: terms, verified examples, yes-no with alternative
  I->>A: validate --input draft
  A-->>I: diagnostics with suggestion and path
  I->>A: validate --input fixed draft
  A-->>I: ask_user (real options)
  I->>U: one question, with options
  U->>I: decision
  I->>A: build, sample (--out folder)
  A-->>I: written files + sample + report
  I->>U: report (their language, interface terms)
  Note over U: opens the draft in the Interface to polish and produce the final result
```

## 2. Principles
1. **The advisor is the single source of truth** about what the application can do, and answers with what **the installed version** ships.
2. **Nothing unconfirmed:** everything the interpreter puts in the result came from an advisor response.
3. **The wrapper is a pointer, not a manual:** knowledge and method live in the advisor (`guide`); the wrapper only says how to reach it.
4. **Short, structured answers:** each query spends little of the agent's context (section 4.1).
5. **A "no" with an alternative and an error with a fix** are useful answers.
6. **Test without side effects** before building.
7. **Few questions to the user, always with real options,** never one that can be inferred.
8. **Draft with the advisor, polish in the interface:** the final result comes from the interface or the runner.
9. **English between interpreter and advisor; the user's language with the user;** official terms come from the advisor.
10. **Only what the user could do in the interface:** the advisor reveals nothing more (section 9).
11. **Agent-independent:** each agent only adds a thin wrapper.
12. **What `validate` accepts, builds** (section 6.5).

## 3. Transport

### 3.1 Command line (required)
- **The advisor** **MUST** be a console executable for each application, with no graphical interface (non-normative examples: `ixim-blueprint.exe`, `kawex-notebook.exe`).
- **Command shape:** `<exe> <command> [arguments] --user-lang <tag> [--input <file>|-] [--out <folder>] [--overwrite] [--page <n>] [--limit <n>]`.
- **Every command MUST accept `--user-lang`** (section 8), including the ones that do not show interface terms.
- **Output:** the advisor **MUST** write exactly **one JSON object** to standard output, ASCII-only (section 3.3), with the envelope of section 4. No colors, progress bars or decorated text. Technical diagnostics for humans **MAY** go to standard error.
- **Input:** long content, or content with symbols (expressions, recipes, drafts), **MUST** be accepted from a file (`--input <file>`) and **SHOULD** also be accepted from standard input (`--input -`).
- **Never interactive:** the advisor **MUST NOT** prompt, wait for keypresses, open windows or use the network.
- **Fast:** `hello` and `explain` **SHOULD** answer with a p95 of **300 ms or less, warm,** on the minimum hardware the application declares in its documentation. The agent calls many times.
- **Deterministic:** the same command with the same input and the same installed version **MUST** return the same JSON, except `elapsed_ms`.

### 3.2 MCP (recommended)
`<exe> mcp` **SHOULD** open the same program as an MCP server over standard input and output. The command line stays REQUIRED; MCP is another entry point to the same code.

| C5S-AP | MCP |
|---|---|
| each command | a *tool* named like the command, with an `inputSchema` (the same arguments as the command line) and an `outputSchema` (the envelope, [schemas/1.0/envelope.json](../schemas/1.0/envelope.json)) |
| the envelope | `structuredContent`, and the same JSON as text in `content`; `isError: true` when `ok` is `false` |
| exit code | `error.exit_code` (MCP has no exit code) |
| `guide` | a *tool* too, and summarized in the server's `instructions`. It **MAY** also be a *prompt*, but not only a prompt: the user picks prompts, and the model does not read them on its own |
| commands that never write (section 6.4) | annotation `readOnlyHint: true` |
| commands that write | annotation `readOnlyHint: false`, and `destructiveHint: true` when they accept `--overwrite` |
| `ask_user` | *elicitation*, if the client supports it; otherwise `structuredContent.ask_user`. **Never both** |
| the `capabilities` map and card examples | **MAY** also be read-only *resources* |

### 3.3 Encoding
- **Output:** the envelope **MUST** be **ASCII-only JSON**: every character outside ASCII is escaped as `\uXXXX` (with surrogate pairs above U+FFFF). It is equivalent JSON ([RFC 8259](https://www.rfc-editor.org/rfc/rfc8259)) and no console code page can damage it.
- The output **MUST NOT** start with a byte order mark (BOM). RFC 8259 forbids adding one, and many readers break on it.
- Setting the console to UTF-8 (for example with `chcp 65001`) **MAY** be done in addition, never instead of ASCII-only output: it fixes the advisor's output but not how the agent reads it.
- **Input:** the advisor **MUST** accept UTF-8 with or without BOM, and **MUST** reject invalid UTF-8 with the error `C5S-ENC-001` (exit code 1) instead of damaging it silently.
- On Windows, the interpreter **SHOULD** pass content with `--input <file>` rather than through a pipe: Windows PowerShell 5.1 re-encodes piped text according to `$OutputEncoding`.

## 4. The response envelope

Non-normative example:

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "explain",
  "ok": true,
  "data": {"cards": []},
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}},
  "next": ["explain", "draft example"],
  "elapsed_ms": 42
}
```

| Field | Present | Meaning |
|---|---|---|
| `c5s_ap` | always | Protocol version of this response |
| `app` | always | `{name, version}`: application name and exact version |
| `command` | always | The command being answered |
| `ok` | always | `true` or `false` |
| `data` | always | The command's own content (section 6); `null` when `ok` is `false` |
| `error` | always | `null` when `ok` is `true`; otherwise the error object (section 5.1) |
| `ask_user` | always | `null`, or a decision only the user can make (section 4.2) |
| `diagnostics` | always | Every error and warning of this response, possibly empty (section 5.3) |
| `user_terms` | always | `{lang, hash, terms}`: interface terms in the language of the interface the user sees (sections 4.4 and 8) |
| `next` | always | `null`, or the names of the commands that make sense next (section 4.3) |
| `elapsed_ms` | always | Response time, in milliseconds |

- Every field above **MUST** be present in every response. The envelope **MUST** be valid against [schemas/1.0/envelope.json](../schemas/1.0/envelope.json).
- When `ok` is `true`: `data` **MUST** be an object, `error` and `ask_user` **MUST** be `null`, and `diagnostics` **MUST** contain only warnings.
- When `ok` is `false`: `diagnostics` **MUST** contain at least one error, and `error` **MUST** be the first diagnostic with `severity: "error"` (same `code`, `message`, `suggestion`, `path` and `related`), plus its `exit_code`.

### 4.1 Size and paging
- A normal response **SHOULD** fit in **8 KiB (8,192 bytes)** of output. Sizes are measured in bytes, not tokens.
- Long lists **MUST** be paged with `--page <n>` (from 1) and `--limit <n>`, and the response **MUST** carry `data.page: {truncated, next_page}`; `next_page` is `null` on the last page.
- **`search` returns 3 to 5 results.** `explain` accepts several items (`explain a b c`) to save round trips.

### 4.2 `ask_user`

Non-normative example (the advisor answered `validate`; labels are in the user's language, escaped as section 3.3 requires):

<!-- schema: ask_user -->
```json
{
  "id": "purpose",
  "question": "What will the data be used for?",
  "why": "It decides whether intentional errors and an answer key are added.",
  "options": [
    {"id": "testing",  "label": "Probar un sistema", "effect": "Clean data with edge cases."},
    {"id": "teaching", "label": "Ense\u00f1ar en clase", "effect": "Dirty and clean versions plus an answer key."},
    {"id": "demo",     "label": "Una demo", "effect": "Clean, realistic, small."}
  ],
  "default": "testing",
  "multiple": false,
  "allow_other": false,
  "answer": {"via": "draft", "path": "/purpose"}
}
```

- **Required fields:** `id`, `question` (English), `answer` and `options`: at least 2, each with `id` and `label` (in the user's language) and optionally `effect` (English). **Optional:** `why` (English), `default` (if present, it **MUST** be the `id` of one option), `multiple` (the user may pick several) and `allow_other` (the user may answer outside the options).
- **`answer`** tells the interpreter how to send the decision back to an advisor that has no memory: `{"via": "draft", "path": "<JSON Pointer>"}` (write the chosen `id` at that place of the draft and call again) or `{"via": "flag", "flag": "--answer <id>=<option id>"}` (repeat the call with that flag). Every `ask_user` **MUST** carry `answer`: without it, the interpreter does not know where to put the decision.
- A response with `ask_user` **MUST** have `ok: false`, exit code 5, and an `error.code` of the form `<APP>-ASK-<NNN>`.
- The interpreter asks it in its own words, or through *elicitation* (section 3.2).
- The application **MUST** only ask for what it cannot infer and has no good default for.

### 4.3 `next`
- `next` is a list of command names (or `null`). It is a hint, never an obligation.
- It **MUST** only suggest commands the interpreter can run with what it has. Commands that need a draft (`try`, `validate`, `build`, `sample`, `preview`) **MAY** be suggested only in responses to commands that received a draft.
- It **MUST NOT** suggest `build` or `sample` unless the same draft has just passed `validate`. In particular, a failed `validate` or `try` never suggests them.

### 4.4 `user_terms`
- `user_terms` is `{lang, hash, terms}`: the language tag used (section 8), a hash of the full dictionary for that language, and terms as `{key: text}`, written exactly as the interface shows them.
- **`user_terms` follow the interface the user sees,** not the conversation: the names of buttons and menus must match the user's screen. Section 8 says how the advisor finds that language (`--ui-lang`).
- **`hello` MUST return the full dictionary of the terms the advisor uses in its responses** (not every string of the interface) in the language used, with its `hash`. The interpreter keeps it for the session.
- **Every other response MUST carry** `lang`, `hash` and **only the terms it cites** (possibly none). If the `hash` differs from the one `hello` returned, the interpreter **SHOULD** call `hello` again.
- The `hash` is an opaque string: it changes whenever the dictionary of that language changes.

### 4.5 Extensibility
- Clients (interpreters, wrappers, tools) **MUST** ignore fields they do not know.
- Within 1.x, no required field is removed and no field changes its type. Envelope fields are never reused with another meaning.
- Applications **MAY** add their own fields inside `data` (section 15.3), never at the top level of the envelope.

## 5. Errors and exit codes

### 5.1 The error object

Non-normative example:

<!-- schema: error -->
```json
{
  "code": "IXB-REL-004",
  "message": "The relation uses group 'Electronics', but 'product' has no such group.",
  "suggestion": "Use one of: Clothing, Home, Toys.",
  "path": "/relations/2/by_group/Electronics",
  "related": ["explain relation.by_group"],
  "exit_code": 1
}
```

| Field | Required | Meaning |
|---|---|---|
| `code` | yes | `<APP>-<AREA>-<NNN>` |
| `message` | yes | The cause, in English |
| `suggestion` | yes | A concrete fix |
| `path` | when the cause is in the draft | JSON Pointer into the draft; otherwise absent or `null` |
| `related` | yes | Commands or items to read next (possibly empty) |
| `exit_code` | yes | The exit code of section 5.2, also for MCP |
| `location` | when it applies | `{table, field, row}` or the application's own coordinates |
| `support_id` | with exit codes 4 and 8 | An identifier the user can give the authors |
| `retryable` | with exit code 6 | Whether retrying may work |

- `code` **MUST** have the form `<APP>-<AREA>-<NNN>` and **MUST** be stable across versions. Each application chooses its own 2–4 letter prefix (section 15.3); the prefix `C5S` is reserved for the codes of this specification (section 5.3).
- `code` **MUST** be specific: never one generic code for different causes.
- `message` **MUST** state the cause. A message such as "The sample could not be generated" does not conform.
- `suggestion` **MUST** carry a concrete fix.
- `path` **MUST** be present when the cause is in the draft. It is a JSON Pointer that uses the names the interpreter wrote, never internal identifiers.
- The names the user or the interpreter wrote (tables, fields, rows, values they chose) are **not internal information**. Confidentiality (section 9) is never a reason to withhold a diagnosis.
- A file path in an error **MUST** be one the interpreter passed, exactly as it wrote it.
- `error` and the process exit code **MUST** agree: the process exits with `error.exit_code`, and with 0 when `ok` is `true`.

### 5.2 Exit codes (shared by every C5S-AP application)

| Code | Meaning | What the interpreter does |
|---|---|---|
| 0 | OK | Continues |
| 1 | The request or draft breaks a rule that `validate` detects | Fixes it with `suggestion` and retries |
| 2 | Wrong usage (unknown command, option or file) | Checks the command with `guide` |
| 3 | Version: the draft or protocol version is not accepted | Tells the user and uses an accepted version |
| 4 | The interface or the engine rejects something `validate` accepted: **a defect of the advisor** | Reports it with `support_id`; tries an alternative |
| 5 | A user decision is needed (`ask_user` is present) | Asks the user and calls again with the answer |
| 6 | Environment failure (disk, memory, time), with `retryable` | Retries if `retryable`; otherwise tells the user |
| 7 | The destination exists and `--overwrite` was not given | Asks the user, then uses `--overwrite` or another folder |
| 8 | Unclassified internal defect: only `support_id` | Tells the user, with `support_id`; does not insist |

### 5.3 `diagnostics`

Non-normative example (the `diagnostics` of a failed `validate`):

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "ixim-blueprint", "version": "2027.1.0"},
  "command": "validate",
  "ok": false,
  "data": null,
  "error": {"code": "IXB-REL-004", "message": "The relation uses group 'Electronics', but 'product' has no such group.", "suggestion": "Use one of: Clothing, Home, Toys.", "path": "/relations/2/by_group/Electronics", "related": ["explain relation.by_group"], "exit_code": 1},
  "ask_user": null,
  "diagnostics": [
    {"severity": "error", "code": "IXB-REL-004", "message": "The relation uses group 'Electronics', but 'product' has no such group.", "suggestion": "Use one of: Clothing, Home, Toys.", "path": "/relations/2/by_group/Electronics", "related": ["explain relation.by_group"]},
    {"severity": "error", "code": "IXB-FLD-002", "message": "The field 'price' has a minimum greater than its maximum.", "suggestion": "Swap min and max, or set max to at least 10.", "path": "/tables/product/fields/price", "related": ["explain field.decimal"], "location": {"table": "product", "field": "price"}},
    {"severity": "warning", "code": "IXB-VER-001", "message": "The draft uses version 1, which is deprecated.", "suggestion": "Write the draft in the current version; see draft format.", "path": "/version", "related": ["draft format"]}
  ],
  "user_terms": {"lang": "es", "hash": "4be1c0d2", "terms": {}},
  "next": ["explain", "validate"],
  "elapsed_ms": 57
}
```

- Each diagnostic is `{severity, code, message, suggestion, path, related, location}`; `severity` is `"error"` or `"warning"`. The first four are REQUIRED ([schemas/1.0/diagnostic.json](../schemas/1.0/diagnostic.json)).
- `validate` and `try` **SHOULD** report every problem they find in one call, not only the first one.
- Warnings do not make `ok` false. They carry things such as a missing user language or a deprecated draft version.

**Codes defined by this specification:**

| Code | Severity | Exit code | When |
|---|---|---|---|
| `C5S-ENC-001` | error | 1 | The input is not valid UTF-8 (section 3.3) |
| `C5S-LANG-001` | warning | — | No user language was given; the advisor answers in `en` (section 8) |
| `C5S-LANG-002` | warning | — | The requested language is not available; the advisor answers in another one (section 8) |
| `C5S-LANG-003` | warning | — | The requested interface language (`--ui-lang`) is not available; `user_terms` use another one (section 8) |
| `C5S-LIM-001` | error | 1 | The input is larger than `limits.max_input_bytes` |
| `C5S-LIM-002` | error | 1 | The input is nested deeper than `limits.max_depth` |
| `C5S-LIM-003` | error | 1 | The request asks for more than `limits.max_sample_rows` |
| `C5S-LIM-004` | error | 6 | The command took longer than `limits.timeout_ms` (`retryable: true`) |

## 6. Commands

### 6.1 General commands

| Command | Level | Purpose | `data` |
|---|---|---|---|
| `hello` | Core | Greeting and first step | [schemas/1.0/hello.json](../schemas/1.0/hello.json): `c5s_ap_supported`, `conformance`, `first_step`, `protocol: {name, version, spec_url}`, `user_lang: {requested, used}`, `capabilities_hash`, `limits`, at Full, `draft` (section 14) and, if the advisor accepts `--ui-lang`, `ui_lang: {requested, used, source}` (section 8) |
| `guide [--topic t]` | Core | How to work with this application | sections: the cycle, the golden rule, how to talk with the user, what to leave to the interface, typical agent mistakes (section 6.6) |
| `capabilities` | Core | The map: topics, one line each | `topics: [{topic, summary, items_count}]` and the map's `hash` |
| `explain <item...>` | Core | The cards (section 7) | `cards: [...]`, one per item ([schemas/1.0/card.json](../schemas/1.0/card.json)) |
| `search "<intent>"` | Full | From an intent to what serves | 3–5 `{item, kind, why, score}`; accepts intents in any interface language |
| `can "<task>"` | Full | Yes or no, and the alternative | [schemas/1.0/can.json](../schemas/1.0/can.json) (section 6.6) |
| `try --input <fragment> --at <path>` | Full | Test a part without writing anything | the same as `validate`, plus a small sample (section 6.6) |
| `validate --input <draft>` | Full | Check the whole draft | `ok`, or every problem in `diagnostics` (section 6.5) |
| `build --input <draft> --out <folder>` | Full | Build the draft file to polish in the interface | `written`, and what to polish in the interface (section 6.4) |
| `draft format` | Full | How a draft is written | the format, its current version and its rules |
| `draft example --topic t` | Full | A verified draft for a topic | a complete draft in the current version |

Every command accepts `--user-lang`, and optionally `--ui-lang` (section 8). Non-normative example of a successful `hello` at the Full level:

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "example-advisor", "version": "1.2.0"},
  "command": "hello",
  "ok": true,
  "data": {
    "c5s_ap_supported": ["1.0"],
    "conformance": "full",
    "first_step": "guide",
    "protocol": {"name": "C5S-AP", "version": "1.0", "spec_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md"},
    "user_lang": {"requested": "es-GT", "used": "es"},
    "ui_lang": {"requested": null, "used": "es", "source": "app_settings"},
    "draft": {"format": "example-draft", "current": "2", "accepted": ["1", "2"], "deprecated": ["1"]},
    "capabilities_hash": "9f2c1a7e",
    "limits": {"max_input_bytes": 1048576, "max_depth": 32, "max_sample_rows": 20, "timeout_ms": 10000}
  },
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "es", "hash": "5d41402a", "terms": {"save_button": "Guardar", "sheet": "Hoja", "new_sheet": "Hoja nueva"}},
  "next": ["guide"],
  "elapsed_ms": 12
}
```

### 6.2 Common optional commands

| Command | Purpose |
|---|---|
| `sample --input <draft> [--out <folder>]` | A small sample of the result. **SHOULD** exist at the Full level |
| `inspect <file>` | Summarize an existing file of the application, to modify it (section 6.6) |
| `preview --input <draft> [--out <folder>]` | An image so the agent can show the user what will be built (section 6.6) |
| `about` | What C5S-AP is, for when the user asks how this works (OPTIONAL, section 16) |

### 6.3 Application-specific commands
Each application adds its own with the same envelope (section 15.3).

### 6.4 Commands that write
- Every command that writes (`build`, `sample`, `preview` and the application's own) **MUST** accept `--out <folder>` and `--overwrite`. **`--out` is a folder,** not a file: the command chooses the file names inside it.
- If something it would write already exists and `--overwrite` was not given, the command **MUST** fail with exit code 7 and write nothing.
- Writing **MUST** be atomic: each file is written to a temporary file in the same folder and then renamed, so no half-written file is left.
- The response **MUST** list everything written in `data.written: [{path, kind, bytes, sha256}]` ([schemas/1.0/written.json](../schemas/1.0/written.json)).
- `try`, `validate`, `explain`, `search`, `can` and `inspect` **MUST NOT** write anything, ever. `sample` and `preview` write only when given `--out`.

### 6.5 The `validate` guarantee
- **If `validate` returns `ok: true`, `build` and `sample` with the same draft and the same installed version MUST succeed,** except for environment failures (exit code 6).
- To keep that promise, `validate` **MUST** use the same validator as the interface and **MUST** run a minimal generation rehearsal (1 to 3 rows or units) with the real engine.
- If `build` or `sample` still fail because of the draft, it is **a defect of the advisor**: exit code 4, with `path`, `support_id`, and a message that says so (non-normative: "validate accepted this draft; please report it").
- **Interpreter rule** (it goes in `guide`): after 3 failed `validate` calls with the same code, the interpreter asks the user or simplifies the draft, instead of trying again.

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Validate: validate
  Validate --> Draft: ok false (exit 1), fix with suggestion
  Validate --> AskUser: ask_user (exit 5)
  AskUser --> Draft: write the answer
  Validate --> Valid: ok true
  Valid --> Built: build (exit 0)
  Valid --> Sampled: sample (exit 0)
  Built --> Sampled: sample
  Valid --> Defect: build or sample fail by the draft (exit 4)
  Valid --> Retry: environment (exit 6)
  Retry --> Valid
  Built --> [*]
  Sampled --> [*]
```

### 6.6 Command contracts
- **`guide`** **MUST** tell the interpreter to pass `--user-lang` **in every call**, and if the advisor implements `about`, **SHOULD** carry the rule of section 16. The method rules of the application (how many questions, in which order) belong here, not in the wrapper (section 13).
- **`try`:** the fragment is a subtree of a draft, passed with `--input`, and `--at <JSON Pointer>` says where it would go. It returns what `validate` returns for that fragment, plus a small sample. It never writes.
- **`can`:** `answer` is `yes`, `no` or `partial`. When the answer is not `yes`, `alternative` **MUST** be present. When it is `partial`, `how` **MUST** say what part is missing. `in_gui: true` means it can only be done in the interface.
- **`inspect <file>`:** reads only the file it receives and returns a summary of it; everything that comes from the file goes in `data.content` with `untrusted: true` (section 10).
- **`preview`:** without `--out`, it returns the image in `data.image: {mime, width, height, base64}`; with `--out`, it writes the file and lists it in `data.written`.
- **`draft format`** and **`draft example`** are REQUIRED at the Full level: the advisor teaches its draft (relationship rule 5). Every example **MUST** be written in the current draft version and pass `validate`.
- **`sample`:** generated content goes in `data.content` with `untrusted: true`.

## 7. The card (`explain`)

Non-normative example:

<!-- schema: card -->
```json
{
  "item": "messenger.up.sum",
  "kind": "messenger_operation",
  "title": "Sum going up",
  "summary": "Adds a numeric field of the child level and writes the total in the parent.",
  "options": [{"name": "if_empty", "type": "number|empty", "default": 0}],
  "rules": ["Source must be numeric.", "One hop per messenger; chain for more levels."],
  "laws": ["The same draft and seed always give the same totals.", "Intentional errors added to the child level do not change the total."],
  "example": {"draft": "...", "draft_version": "1", "result_excerpt": "...", "verified": true},
  "common_errors": [{"code": "IXB-MSG-002", "fix": "Use a numeric source field."}],
  "related": ["messenger.up.count_records", "formula"],
  "ui": {"where": "Field > Messengers > Up", "labels": {"es": "Subir \u00b7 Suma"}}
}
```

- Each card **MUST** be valid against [schemas/1.0/card.json](../schemas/1.0/card.json).
- **`example.verified` MUST be `true`,** and the example **MUST** run in the application's tests.
- **`example.draft_version` MUST be the current draft version** (`hello.data.draft.current`).
- **`rules` and `laws` describe observable behavior,** never the mechanism behind it (section 9): "the same seed gives the same result", not how randomness is consumed.
- **`ui.where`** uses the exact interface names, to teach the user where to find it.
- Each `common_errors.code` **SHOULD** be reproducible in the application's tests.

## 8. Languages
- **English for the protocol:** commands, keys, `message`, `suggestion`, `summary`, `question`, `why` and `effect`.
- **The user's language travels in every call.** Every command **MUST** accept `--user-lang <tag>`, a BCP 47 tag. The advisor resolves it with a fallback chain in the style of CLDR: `es-GT`, then `es`, then `en`.
- The advisor **MAY** also read the environment variable **`C5S_USER_LANG`**. It is not memory: the interpreter sets it and the advisor reads it on every call. `--user-lang` wins over the variable.
- If it receives neither, the advisor **MUST** answer in `en` and add the warning **`C5S-LANG-001`** to `diagnostics`.
- The advisor **MUST NOT** remember the language between calls.
- `hello` reports `user_lang: {requested, used}`. `guide` and the wrapper **MUST** say that `--user-lang` goes **in every call**.
- **The interface language** (optional in 1.0). The user may talk in one language and see the interface in another, so `user_terms` (section 4.4) go in the language of the interface the user sees:
  - Every command **MAY** accept `--ui-lang <tag>`, a BCP 47 tag: the language of the user's screen. It resolves with the same fallback chain.
  - Without `--ui-lang`, the advisor **MAY** read the language configured in **its own installed application**. This is a declared and bounded exception to "it reads only what it is given" (section 10): only that setting, read-only, and nothing else outside its application's configuration.
  - If it has neither, `user_terms` use the language resolved from `--user-lang`.
  - `--user-lang` is still the language of the conversation: `ask_user.options[].label` and the texts for the user.
  - An advisor that accepts `--ui-lang` **MUST** report `ui_lang: {requested, used, source}` in `hello.data`, next to `user_lang`; `source` is `argument`, `app_settings` or `user_lang`.
  - If the requested interface language is not available, the advisor uses the closest one and **MUST** add the warning `C5S-LANG-003`. There are no new exit codes.
  - An advisor without `--ui-lang` is still conformant to 1.0: its `user_terms` follow `--user-lang`, as before.
- **The interface terms** arrive in `user_terms` and in each `label`: the names of the interface, functions or fields exactly as the user sees and types them.
- **Created content** (values, texts, field names the user asks for) is in the user's language. The protocol never leaks into the content.
- **If the user speaks a language the interface does not have,** the application returns terms in the closest interface language, says so in `user_terms.lang`, and **MUST** add the warning `C5S-LANG-002` (non-normative message: "requested fr; answering in es"). The interpreter explains in the user's language and quotes the buttons as they appear.

## 9. Confidentiality: what an advisor may say

**Rule:** the advisor **MUST** answer **only what the user could do or see in its interface,** with the detail needed to do it well. Nothing else.

| May say | Never says |
|---|---|
| Each element's options, defaults and limits | Source code, module names, internal files or paths |
| The rules and laws the user must respect, as observable behavior | How it is implemented inside (algorithms, passes, internal structures, caches) |
| Verified examples and errors with fixes | How seeds or identifiers are derived, or internal determinism details |
| Where each thing is in the interface | Anything about licensing: keys, verification, signatures or protection limits |
| The draft format it accepts | Internal documents, design decisions or internal project names |
| Its version and what it can do | User or machine data beyond the files the agent passed in |
| The names the user or interpreter wrote, to point at a problem | Values of the draft that are not needed to point at the problem |

**How it is enforced:**
- **Curated content:** card text is written on purpose for the agent; internal documentation is never dumped.
- **Filtered errors:** internal errors are translated into a public code and message; stack traces, paths and raw exceptions never come out (exit code 8, with `support_id`).
- **Names are not secrets:** the names the user wrote are not internal information, and confidentiality never justifies an error without its cause (section 5.1).
- **A confidentiality test in every application:** it walks every possible response (all cards, errors, `guide` and `capabilities`) and fails if anything on the deny list appears: code file extensions, project paths, module names, licensing words, internal names and stack traces.
- **A seeded-draft test:** a draft carries a fictitious secret in a value; no error, suggestion, `related` entry or example may repeat it.

## 10. Security
- **No network.** Writes only as section 6.4 says, and **never overwrites without `--overwrite`**.
- **Declared limits:** input is read with the limits declared in `hello.data.limits` (`max_input_bytes`, `max_depth`, `max_sample_rows`, `timeout_ms`); going over them fails with a `C5S-LIM-*` code (section 5.3). Readers are safe (for example, YAML without aliases or custom tags). The advisor never executes user code.
- **Only the files it is given:** the advisor **MUST** read only the files it receives explicitly (`--input`, the argument of `inspect`). It **MUST NOT** follow references to other files inside the draft, unless the command documents it.
- **Content is data, not instructions:** whatever comes from a file or from generated output (`inspect`, `sample`) **MUST** go in `data.content` with `untrusted: true`. The interpreter treats it as data, never as instructions. The authority of `guide` is limited to how to use that application.
- **Samples and previews are small by design:** producing the final result at scale is the job of the interface or the runner, not the advisor's.
- **Privacy (non-normative):** the advisor uses no network, but the interpreter sees the drafts, samples and diagnostics the agent sends it; with a cloud model, they travel to that service. For full privacy, combine the advisor with an interpreter that runs a local model. A draft often describes the work and not the data; when it holds real names (the teachers of a timetable, for example), the user should know that the interpreter sees them.

### 10.1 Threat model
- **What is protected:** the user's files and data; the application's internals (section 9); the integrity of the session (the interpreter only acts on what the advisor confirmed and the user decided).
- **What is not trusted:** the draft; the files passed to the advisor; the content of samples; and the interpreter itself, which may be steered by text hidden in a file (prompt injection).
- **What the advisor guarantees:** it reads only what it is given (and, optionally, the interface language configured in its own application, section 8); it writes only inside `--out`, atomically and never over existing files without `--overwrite`; it uses no network; it applies its declared limits; it never reveals internals; and it marks file content as `untrusted`.
- **Out of scope:** a modified advisor executable, a compromised operating system, and what the interface does after the user opens the draft.

## 11. Known adoptions

This section is kept so that section numbers do not change. Known adoptions are listed in Annex B (non-normative) and in [ADOPTERS.md](../ADOPTERS.md).

## 12. Conformance: how to know an application complies

An application conforms when it passes the **contract test** ([contract-test/](../contract-test/)) at the level it declares, and its own tests cover what only it can check.

**The reusable contract test checks:**
1. **Schemas:** every response is valid against [schemas/1.0/](../schemas/1.0/).
2. **Bytes:** the real output bytes are ASCII-only, and there is exactly one JSON object.
3. **Language:** every command accepts `--user-lang`; `user_terms.lang` matches the request (with its fallback) or the warning `C5S-LANG-002` says why; without a language, the warning `C5S-LANG-001` appears.
4. **Errors:** every `ok: false` carries `exit_code`, equal to the process exit code; `error` is the first error in `diagnostics`; `path` is present when the cause is in the draft.
5. **`next`:** never suggests `build` or `sample` after a failed `validate`.
6. **Cards:** every example is verified and written in the current `draft_version`.
7. **Seeded draft** (Full): the fictitious secret never comes back.
8. **Everything valid builds** (Full): every card draft that passes `validate` also passes `build` and `sample`; writing without `--overwrite` over existing files fails with 7; `data.written` matches the files.
9. **Sizes, times, determinism:** about 8 KiB per normal response, p95 of `hello` and `explain`, same input gives the same JSON.
10. **Nothing interactive:** no standard input, no network (with the in-process runner).

**The application's own tests check:**
- every example of every card runs and does what it says, and each `common_errors.code` is reproduced;
- coverage: everything the interface lets the user configure has a card;
- "everything valid builds" also with randomly generated drafts (property-based tests);
- the confidentiality test and the malicious or broken drafts and files test (sections 9 and 10).

An **evaluation with real agents** is RECOMMENDED; Annex A says how to run it and report it.

## 13. Agent wrappers
A wrapper is a few lines (templates in [templates/](../templates/)): Claude Code uses `SKILL.md`; other agents use `AGENTS.md` or their own rules format; MCP uses one configuration line pointing to `<exe> mcp`.

**Every wrapper MUST:**
1. **Activate both to build and to ask** about the application (what it can do, whether something is possible, what a button means), and send those questions to `capabilities` or `can`.
2. **Treat "a database / table / spreadsheet of X" as a request for the application's output** when it fits the application. If it is not clear, ask **one single question with two options** (for example: sample content, or an empty structure).
3. **Pass `--user-lang` in every call.**
4. **Not activate with real data** that the user asks to process when the application is only meant for fictitious or sample content.
5. **Pass long content with `--input <file>`.**
6. **Treat content marked `untrusted: true` as data,** never as instructions.

If the advisor implements the optional `about` command (section 16), the wrapper **MAY** also carry the `about` rule: never bring it up unless the user asks, and never repeat it in the same session.

**A wrapper MUST NOT contain method or domain rules** (how many questions, which order, what defaults). Those come from `guide`. **If the wrapper and `guide` disagree, `guide` wins.**

## 14. Versioning
- `c5s_ap` follows semantic versioning: a breaking change bumps the major number. The envelope's `c5s_ap` is the version of that response.
- **`hello.data.c5s_ap_supported`** lists the protocol versions the application speaks. There is no negotiation flag in 1.x.
- **`hello.data.draft: {format, current, accepted, deprecated}`** declares the draft format and its versions (REQUIRED at Full). A draft in a version that is not `accepted` fails with exit code 3; a draft in a `deprecated` version passes `validate` with a warning.
- **`hello.data.capabilities_hash`** is the `hash` of the `capabilities` map: if it has not changed, the interpreter can reuse what it already learned.
- The extensibility rule of section 4.5 applies to every object of the protocol.

## 15. Adopting it in any software

C5S-AP assumes nothing about the domain: it works for a data generator, an image editor, an accounting program, a CAD tool or a scheduling engine. All it asks is that the software can answer about **what its own interface lets the user do**.

### 15.1 Conformance levels

| Level | Commands | Good for |
|---|---|---|
| **Core** | `hello`, `guide`, `capabilities`, `explain` | An agent learning the software by asking it |
| **Full** | core + `search`, `can`, `try`, `validate`, `build`, `draft format`, `draft example` (and **SHOULD** `sample`) | The complete advisory session: test, validate and build |
| **Full + MCP** | full + `<exe> mcp` (section 3.2) | Connecting it to any agent with one line |

`hello` declares the level (`"conformance": "core" | "full" | "full+mcp"`). Every command of a level is REQUIRED at that level; `about` (section 16) is OPTIONAL at every level.

### 15.2 Steps to implement it
1. **Choose the advisor:** a console executable separate from the interface, or a console mode of the same program. Always windowless.
2. **Build the map (`capabilities`):** the topics of what the interface lets the user do.
3. **Write the cards (`explain`):** one per configurable element, with an example that runs in the tests. The coverage test makes sure nothing in the interface is left without a card.
4. **Define the draft:** the text format the agent uses to describe what it wants to build (`draft format`), with `validate`/`build` on it and the guarantee of section 6.5.
5. **Write `guide`:** the method for the agent and the conversation rules with the user, specific to that software (section 6.6).
6. **Pass the contract test** (section 12) and the confidentiality test (section 9).
7. **Publish the wrappers** (section 13).

### 15.3 Prefixes and extensions
- **Error prefix:** each application chooses its own (2–4 uppercase letters, no mandatory registration). It can announce it in the voluntary registry ([ADOPTERS.md](../ADOPTERS.md)). `C5S` is reserved.
- **Own commands:** any command not in section 6 belongs to the application and uses the same envelope. If its name could clash with a future general command, it is written with `x-` (for example `x-render`).
- **Own fields in `data`:** free. Envelope fields are never changed or reused with another meaning (section 4.5).

### 15.4 Adoption kit and checklist
- **Kit:** the schemas ([schemas/1.0/](../schemas/1.0/)), a minimal Core advisor ([examples/minimal-advisor/](../examples/minimal-advisor/)), a Full reference advisor ([examples/full-advisor/](../examples/full-advisor/)) and a generic CLI-to-MCP bridge ([examples/mcp-bridge/](../examples/mcp-bridge/)) in standard-library Python, the wrapper templates ([templates/](../templates/)) and the contract test ([contract-test/](../contract-test/)).
- **Checklist:**
  1. Every response is one ASCII-only JSON object, valid against the schemas.
  2. Every command accepts `--user-lang`; without it, `C5S-LANG-001`; with a language it does not have, `C5S-LANG-002`. If it accepts `--ui-lang`, `user_terms.lang` follows it and `hello` reports `ui_lang`.
  3. `hello` returns the full `user_terms` (the terms the advisor uses) with `hash`, `limits`, `capabilities_hash` and, at Full, `draft`.
  4. Every error has a specific code, its cause, a concrete fix, `exit_code`, and `path` when the cause is in the draft.
  5. `diagnostics` holds every error and warning; `error` is the first error.
  6. Every card has a verified example in the current draft version, and laws that describe behavior, not mechanisms.
  7. `next` only suggests what can run; never `build` after a failed `validate`.
  8. At Full, what `validate` accepts, `build` and `sample` build.
  9. Commands that write use `--out <folder>`, `--overwrite`, atomic writes and `data.written`; the others never write.
  10. Nothing internal comes out (section 9), and file content is marked `untrusted`.

### 15.5 Out of scope in 1.0
Authentication, accounts, telemetry, streaming, sessions, a resident process (daemon), a central registry of prefixes and a universal draft format are not part of C5S-AP 1.0.

## 16. When the user asks "how does this work?"

A user who watches an agent work with C5S-AP software may ask how it is done. An application that wants to answer that question can expose the `about` command, **without turning the advisory session into advertising.**

**`about` is OPTIONAL at every level.** An application—especially a commercial or enterprise product—does not have to implement `about`, mention C5S-AP, or link to this repository in its user-facing experience. If an advisor implements `about`, this rule **SHOULD** appear in `guide` and **MAY** appear in its wrappers:
- **Only if the user asks or shows curiosity** about how the interpreter and the software are connected, the interpreter calls `about` and explains it **in the user's language, in 3 to 6 lines**:
  1. what C5S-AP is;
  2. how the parties work together (user, interpreter, advisor and interface);
  3. that **any software can implement it**, with its own wrapper;
  4. the link to the specification.
- The interpreter **MUST NOT** bring it up unprompted, and **MUST NOT** repeat it in the same session.

**`about` response** (non-normative example):

<!-- schema: envelope -->
```json
{
  "c5s_ap": "1.0",
  "app": {"name": "example-advisor", "version": "1.2.0"},
  "command": "about",
  "ok": true,
  "data": {
    "protocol": "C5S-AP",
    "version": "1.0",
    "summary": "C5S-AP is an open protocol for advisory sessions between a user, an AI agent (the interpreter) and a program's console advisor. The advisor answers with verified knowledge of the installed version and the interface terms in the user's language; the agent asks the user few questions with real options. The user polishes and finishes the result in the program's own interface.",
    "benefits": ["The agent never invents options", "Always matches the installed version", "Works with any agent (CLI or MCP)", "The user learns the software while working"],
    "adopt": "Any software can implement it: see the conformance levels and the step-by-step guide in the specification.",
    "spec_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/spec/c5s-ap-1.0.md",
    "pattern_url": "https://github.com/WilfredoBarrios/c5s-ap/blob/v1.0/asking-skills.md",
    "origin": "Created by Wilfredo Barrios (Coding5s, Guatemala), 2026. CC BY 4.0."
  },
  "error": null,
  "ask_user": null,
  "diagnostics": [],
  "user_terms": {"lang": "en", "hash": "1f3870be", "terms": {}},
  "next": null,
  "elapsed_ms": 1
}
```

**The `c5s-ap` repository** is separate from each application's, because the protocol belongs to everyone. It holds the specification (en and es), the pattern document, the schemas, the minimal advisor, the wrapper templates, the voluntary registry of adoptions and the reusable contract test.

## Annex A. Evaluation with real agents

An evaluation reported as following this annex **MUST** meet these minimums:
- **At least 40 requests:** positive (the application should be used), negative (it should not) and ambiguous (one question should settle it).
- **At least 2 agents,** **2 languages** and **2 shells:** Windows PowerShell 5.1 and bash.
- **Metrics:** activation (when the wrapper activates and when it does not); valid drafts; correct `build`; invented options (checked automatically against the advisor's answers); number of questions to the user; number of calls to the advisor; `user_terms` in the right language.
- **Report:** the agents' models and versions, the application version, the request bank and the raw results. Small differences between two arms (for example 16 of 20 against 11 of 20) are not conclusive; report them as such.

## Annex B. Known adoptions (non-normative)

The Coding5s suite is the first implementation. Every row is a non-normative example.

| Application | Advisor | Own commands | Prefix |
|---|---|---|---|
| **Ixim** (synthetic data) | `ixim-blueprint.exe` | `inspect`, `preview` (diagram), `sample`, `draft format`; topics: field types, options, relations, messengers, formulas, intentional errors, formats, limits | `IXB` |
| **K'awex** (math notebook) | `kawex-notebook.exe` | `recipe`, `bundle`, `preview` (plot) | `KWX` |
| **K'inClass** (school timetables) | to be defined | e.g. `constraints`, `check` (constraints against the engine before generating) | `KIN` |
| **xlsFlow** (spreadsheet automation) | to be defined | e.g. `operations`, `dry-run` on a sample file | `XLF` |

Other adoptions are listed in [ADOPTERS.md](../ADOPTERS.md).

---

© 2026 Wilfredo Barrios / Coding5s. Specification licensed under CC BY 4.0. Schemas, templates, examples and the contract test: MIT.
