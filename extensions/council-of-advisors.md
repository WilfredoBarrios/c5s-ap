# C5S-AP · Council of advisors (draft 0.2.1)

> *Versión en español: [council-of-advisors.es.md](council-of-advisors.es.md)*

**Author:** Wilfredo Barrios · Coding5s, Guatemala. **License:** CC BY 4.0. Schemas, examples and `check_examples.py` in [council/](council/): MIT.

**What it is, for whom, and that it is optional.** The Council of advisors is an **optional extension** of C5S-AP 1.0 for suites whose knowledge does not fit in one advisor: several independent modules, each with its own team and rules, that exchange results through typed ports (for example, a math notebook where one module solves equations and another one draws charts). A **lead advisor** routes the agent's requests to **specialist advisors**, keeps the shared values in a **Storehouse**, and builds the whole work. If your software is one application with one kind of project file, you do not need it: use a single advisor ([guide](../guides/single-advisor.md)). The step-by-step guide for this mode is [guides/council.md](../guides/council.md).

## 0. Status, scope and non-goals

- **Status:** experimental draft 0.2.1 (0.2 with the fixes of an external review: section 5, section 8 and the CHANGELOG). **It is not part of C5S-AP 1.0.** It is published to be implemented and measured; comments go to the repository's *issues*.
- **What it is:** an extension in which the knowledge of one application is split among several **specialists**, coordinated by one **lead advisor**. Each one is a C5S-AP 1.0 advisor.
- **What it inherits from [C5S-AP 1.0](../spec/c5s-ap-1.0.md), without repeating it:** the roles (user, interpreter, advisor, interface, runner), the envelope with `diagnostics` and `error.exit_code`, the exit codes, JSON Pointer paths, ASCII-only JSON output and validated UTF-8 input, `--user-lang` in every call (also to each specialist), `user_terms` with `hash`, `ask_user` with `answer`, the rules of `next`, the extensibility rule, the commands that write (`--out`, `--overwrite`, atomic writes, `data.written`), transport, confidentiality and the threat model. This document only states what the Council adds or makes precise.
- **Non-goals of 0.2:** third-party specialists, intermediate leaders, specialists talking to each other, parallel execution and a persistent process mode (section 15 and "Out of scope").

## 1. Terminology and normative language

- The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** are to be interpreted as described in BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119), [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) when, and only when, they appear in capitals. The Spanish version uses **DEBE**, **NO DEBE**, **DEBERÍA**, **NO DEBERÍA** and **PUEDE** with the same meaning.
- Every example is non-normative; when an example and the text disagree, the text wins. Every JSON block of this document is equal to a file of [council/examples/](council/examples/) or valid against a schema of [council/schemas/](council/schemas/); `check_examples.py` checks it.
- **Lead advisor:** the advisor the interpreter starts with; it directs, validates the whole and builds.
- **Specialist:** an advisor that owns one or more sections and is the authority on their content.
- **Section:** a named part of the recipe, owned by exactly one specialist.
- **Port:** a typed input or output of a section (`inputs`, `outputs`).
- **Council recipe:** the single document that holds the state of the work (section 7).
- **Storehouse:** the shared values of the recipe (section 8).
- **Directory:** the lead's list of specialists, with their cards and availability (section 5).
- **Local registry:** the file that says how to run each advisor (section 4).
- **Seal:** the fingerprint a specialist returns when its section passes `validate` (section 9.3).

## 2. Roles, sources of truth and trust boundaries

**Sources of truth:** each specialist is the source of truth of **its domain**; the lead is the authority on **the structure, the compatibility and the building of the whole**. The user still decides; the interpreter still proposes.

| Party | Does | MUST NOT |
|---|---|---|
| **Lead** | Holds the directory; defines the Storehouse keys; routes (`data.route`); reports `status`; validates structure, whole and buildability; builds and publishes | Relay the conversations with specialists; judge the content of a section; replace a failed section with a default |
| **Specialist** | Answers about its area; teaches the shape of its sections; validates their content and returns a seal; builds its sections when the lead asks | Direct the interpreter to another specialist; write to the Storehouse; talk to other specialists; ask for anything outside its scope |
| **Interpreter** | Asks the lead for directions; talks with each specialist directly; writes the recipe and copies seals; carries the user's decisions to the Storehouse; sends each specialist only its projection | Run anything that is not in the local registry; mark a section as validated by itself; join sections without the lead |

**Trust boundaries:** the recipe, the content of sections and the answers of specialists are untrusted data for the lead (it re-checks them). The interpreter trusts no command line given by an advisor: it only runs what the local registry lists.

## 3. Conformance

| Profile | Requires |
|---|---|
| **Specialist** | C5S-AP 1.0 Core (`hello`, `about`, `guide`, `capabilities`, `explain`), plus `validate` and `try` of its sections (sections 9 and 10), plus `build` of its sections when the lead asks (section 11). Its `hello` carries `data.council_card` (section 5) |
| **Lead** | C5S-AP 1.0 Full, plus `status` (section 11.5), `data.route` in `search` (section 6) and `data.council` in `hello` (section 5); `validate` and `build` work on the whole recipe |

- **Level `full+council`:** the lead meets the Lead profile and every specialist of its local registry meets the Specialist profile. The lead's `hello` declares `"conformance": "full+council"`; a specialist's declares `core`, because its `validate`, `try` and `build` only cover its own sections. This corrects draft 0.1, which asked specialists for "Core with `validate`".
- A lead **MAY** also offer MCP (C5S-AP 1.0, section 3.2).

## 4. Identity of the advisors and local registry

- **An advisor is a logical unit, not a file.** Each one has an opaque `advisor_id`. The local registry **MAY** point several `advisor_id` to the same executable with `--advisor <id>`, or each to its own executable; this specification does not require either.
- **The local registry** is `council-registry.json`, installed with the application **in the same folder as the lead's executable**. It is written by the installer; no advisor dictates it. Schema: [council-registry.schema.json](council/schemas/council-registry.schema.json).

<!-- example: council-registry.json -->
```json
{"council_registry": "1",
 "lead": {"advisor_id": "lead", "exe": "app-advisor.exe", "args": ["--advisor", "lead"]},
 "advisors": [
  {"advisor_id": "symbolic", "exe": "app-advisor.exe", "args": ["--advisor", "symbolic"]},
  {"advisor_id": "plot", "exe": "plot/app-plot.exe", "args": []}]}
```

- **How the interpreter runs an advisor:** it looks up the `advisor_id` in the registry and starts `exe` (relative to the registry's folder) with `args` followed by the C5S-AP command and its arguments, as an argument vector. It **MUST NOT** use a shell (`cmd`, `sh`, `powershell` or similar), **MUST NOT** add free arguments, and **MUST NOT** run anything that is not in the registry.
- An `advisor_id` that is not in the registry: the interpreter stops without starting any process (`CNC-REG-001`, exit code 2). An entry with an absolute path, `..`, a shell or unsafe arguments is invalid (`CNC-REG-002`, exit code 2).
- **Availability:** the lead's `hello` runs the `hello` of every specialist in the registry. A specialist that does not answer correctly is listed as `unavailable`, with the warning `CNC-AVL-001`, and is left out of routing; the session goes on.

## 5. The directory

- **Each specialist's `hello`** carries `data.council_card`: [directory-card.schema.json](council/schemas/directory-card.schema.json).
- **Ownership, capability and dependency are different things:**
  - `sections`: the sections it controls, by name, each one with its own `schema_version`, `section_schema_hash`, `inputs` and `outputs`. A specialist **MAY** own several sections; the card **MUST** list at least one. **Ownership is exclusive:** two specialists claiming the same section is an installation defect (`CNC-OWN-002`, exit code 8).
  - `capabilities`: what it knows how to do. Capabilities **MAY** overlap between specialists.
  - `inputs` and `outputs` of each section: the typed ports. `inputs` say what that section accepts from other sections; `outputs` what it produces. A port type is a media type.
- `keywords` and `not_mine` (explicit exclusions) help routing. `needs_storehouse` lists the Storehouse keys it uses, each with `type` and `meaning`.
- **The section schema** (a JSON Schema 2020-12 of the section content) is not in the card: the card carries only its `section_schema_hash` (`sha256:` and the SHA-256 of its RFC 8785 form) and `schema_version`. The full schema comes from the specialist's `explain --schema <section>` (`directory-card.schema.json#/$defs/section_schema_answer`; example: [section-schema.chart.json](council/examples/section-schema.chart.json)), and its hash **MUST** match the card. This keeps the lead's `hello` small with many specialists.

<!-- example: directory-card.plot.json -->
```json
{"advisor_id": "plot", "version": "0.2.0", "area": "charts",
 "keywords": ["plot", "chart", "axis", "graph"], "not_mine": ["ode", "notebook layout"],
 "capabilities": ["plot.2d", "plot.scatter"],
 "needs_storehouse": [{"key": "user_lang", "type": "string", "meaning": "language of the user and of labels"}],
 "sections": {"chart": {"schema_version": "1",
  "section_schema_hash": "sha256:6cdffd6defa067a3d541c8c4ebbbc18325098748b76990447bb3ab9181a95a58",
  "inputs": {"series": {"accepts": ["application/vnd.example.series+json"]}},
  "outputs": {"figure": {"type": "image/svg+xml"}}}}}
```

- **The lead's `hello`** carries `data.council`: the directory, with `council: "0.2.1"`, every advisor with `status` (`available` or `unavailable`) and its card, and `storehouse_keys` (section 8). Schema: `directory-card.schema.json#/$defs/directory`; example: [directory.lead-hello.json](council/examples/directory.lead-hello.json).
- **What the directory reveals:** areas, keywords, exclusions, capabilities, ports, Storehouse keys and section shapes. Never the inside of a specialist (its rules, algorithms or files).

## 6. Routing: `data.route`

- The lead's `search` returns **`data.route`** ([route.schema.json](council/schemas/route.schema.json)). **`next` keeps exactly its C5S-AP 1.0 meaning** (a list of command names).
- `route.status` is one of:
  - **`matched`:** `steps` is an ordered list of one or more `{advisor_id, command, topic, section}`. A request that spans several domains ("solve this equation and plot it") gives several steps, in the order to follow.
  - **`ambiguous`:** several specialists could serve; `candidates` lists at least two, with `why`, and `steps` is empty. The lead **MUST NOT** choose in silence. If the choice belongs to the user, the response carries `ask_user` (exit code 5, `CNC-ASK-001`); otherwise, the warning `CNC-RTE-002`, and the interpreter refines the request.
  - **`uncovered`:** no specialist serves; `steps` is empty, `alternative` is REQUIRED, and the response carries the warning `CNC-RTE-001`. It is a "no" with an alternative, so `ok` is `true`.
- Routing **MUST NOT** use scores. It **MUST** skip `unavailable` specialists.

<!-- example: envelope.lead-search.json -->
```json
{"c5s_ap": "1.0", "app": {"name": "example-lead", "version": "0.2.0"}, "command": "search", "ok": true,
 "data": {"route": {"status": "matched",
  "steps": [{"advisor_id": "symbolic", "command": "explain", "topic": "ode.solve", "section": "ode"},
            {"advisor_id": "plot", "command": "explain", "topic": "plot.2d", "section": "chart"}],
  "reason": "The request asks to solve an equation and to plot its solution."}},
 "error": null, "ask_user": null, "diagnostics": [],
 "user_terms": {"lang": "es", "hash": "7c2e91d0", "terms": {}}, "next": ["explain"], "elapsed_ms": 21}
```

Other examples: [route.ambiguous.json](council/examples/route.ambiguous.json) and [route.uncovered.json](council/examples/route.uncovered.json).

## 7. The Council recipe

### 7.1 Identity and revision
- The recipe is a JSON document ([council-recipe.schema.json](council/schemas/council-recipe.schema.json)) with `council_recipe: "0.2"`, `recipe_id` (a UUID that identifies the work, created by the interpreter), `revision` (an integer that the interpreter **MUST** increase by 1 with every change it writes), `goal`, `storehouse` and `sections`.

### 7.2 Sections
- Each section is `{advisor_id, status, seal, inputs, content}`. `advisor_id` **MUST** own the section: the section name is a key of its card's `sections` (`CNC-OWN-001`, exit code 1). `content` **MUST** be valid against that section's schema (section 5).
- `status` is `draft`, `validated`, `ready`, `stale` or `failed` (section 9.4). The interpreter writes it from the answers it receives; **the lead never trusts it** and derives it from the seals.

### 7.3 Ports
- `inputs` maps each input port to `{"from": "<section>.<port>"}`. The referenced section **MUST** exist and its owner **MUST** declare that output port (`CNC-DEP-002`), and the output's type **MUST** be among the types the input `accepts` (`CNC-DEP-003`). Both exit with code 1.

<!-- example: council-recipe.stale.json -->
```json
{"council_recipe": "0.2", "recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 4,
 "goal": "Resolver y graficar y' = -2y con y(0) = 1",
 "storehouse": {
  "user_lang": {"value": "es", "type": "string", "meaning": "language of the user and of labels", "revision": 2, "from": "user", "asked_by": "lead"},
  "seed": {"value": 20261212, "type": "integer", "meaning": "seed of every random choice", "revision": 1, "from": "lead"},
  "precision": {"value": 4, "type": "integer", "meaning": "decimal digits shown in results", "revision": 1, "from": "user", "asked_by": "symbolic"}},
 "sections": {
  "ode": {"advisor_id": "symbolic", "status": "ready",
   "seal": {"hash": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03", "advisor_id": "symbolic",
            "advisor_version": "0.2.0", "schema_version": "1", "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}},
   "inputs": {},
   "content": {"equation": "dy/dx = -2*y", "initial": "y(0) = 1", "range": [0, 5], "points": 51}},
  "chart": {"advisor_id": "plot", "status": "stale",
   "seal": {"hash": "sha256:fdff96883cdb3a4ba19d08381c3c0beeaf9658c01dca539a79dde93fb091652c", "advisor_id": "plot",
            "advisor_version": "0.2.0", "schema_version": "1", "storehouse": {"user_lang": {"revision": 1, "value_hash": "sha256:50eac10e7966a04e139902940a2a8e129a4597574c709cb8d01939ace56ff9c3"}},
            "inputs": {"series": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03"}},
   "inputs": {"series": {"from": "ode.series"}},
   "content": {"plot_type": "2d", "axes": {"x": "t", "y": "y(t)"}, "title": "Decaimiento exponencial"}}}}
```

`chart` is `stale` because `user_lang` went from revision 1 to 2 after `plot` sealed it.

### 7.4 Projection
- The interpreter **MUST** send a specialist only its **projection**: the header (`council_recipe`, `recipe_id`, `revision`, `goal`), the section it works on, the sections its `inputs` come from, and the Storehouse keys of its `needs_storehouse`. The projection has the same shape as the recipe. Example: [council-recipe.projection-chart.json](council/examples/council-recipe.projection-chart.json).
- **Only the lead receives the whole recipe,** to validate and build.

## 8. The Storehouse

The Storehouse exists only in the Council: it holds the values that several specialists share. With a single advisor there is no Storehouse; those values live in the draft.

- **Keys:** the lead defines them in `hello.data.council.storehouse_keys`, each with `key`, `type` and `meaning` (and explains them with `explain storehouse`). **The key name is the identifier.** The interpreter **MUST NOT** invent keys (`CNC-STO-001`, exit code 1).
- **Entries:** `{value, type, meaning, revision, from, asked_by}` ([storehouse-entry.schema.json](council/schemas/storehouse-entry.schema.json)). `from` is `user` (a user decision, with `asked_by`: who needed it) or `lead` (a common value the lead supplies). `value` **MUST** match `type` (`CNC-STO-002`, exit code 1).
- **Specialists' keys:** a specialist **MUST NOT** declare in `needs_storehouse` a key the lead did not define (`CNC-STO-004`), nor a lead key with another `type` (`CNC-STO-003`); both are installation defects (exit code 8), and the lead lists that specialist as `unavailable`. `meaning` is documentation: it is not compared.
- **Who writes:** only the interpreter, with the user's decisions and the lead's values. Specialists **MUST NOT** write to it.
- **Changing a value** is a new decision: the interpreter increases its `revision` (and the recipe's), and every section that used the key becomes `stale` through its seal (section 9). The seal also records a hash of the value, so a value changed without a new revision also makes those sections `stale`.
- **Build first, ask later:** the lead **SHOULD** fill every key that has a good default itself (`from: "lead"`; for example the user's language from `--user-lang`), and list those values in `status.storehouse_defaults`. The user can change them later, like any other decision.
- **Shared questions in one batch, only when needed:** the lead's `status` lists in `storehouse_missing` only the keys without a good default, and returns one C5S-AP 1.0 `ask_user` per key in `questions`. The interpreter **SHOULD** ask them together, in one message. Example: [status.questions.json](council/examples/status.questions.json).
- **Where the answer goes:** `answer: {"via": "draft", "path": "/storehouse/<key>/value"}`: the value of the entry, never the whole entry. Each option **MAY** also carry `value`, with the real type of the key (allowed by the extensibility rule of `ask_user`); the interpreter writes that `value`. If an option has no `value`, the lead converts its `id` to the key's `type` and, if it cannot, rejects it with `CNC-STO-002`.
- **A specialist's `ask_user`** **MUST** only ask for keys of its `needs_storehouse` (`answer.path` `/storehouse/<key>/value`) or for decisions of its own sections (`/sections/<its section>/...`). Anything else is a protocol error (section 12): the interpreter does not ask the user.

## 9. Dependencies and life cycle

### 9.1 Graph
- The sections and their `inputs` form a directed graph. A cycle is an error before building (`CNC-DEP-001`, exit code 1).

### 9.2 Order
- The lead computes the **topological order**; when several sections are ready at the same time, the one whose name comes first in code point order goes first. The same recipe always gives the same order.

### 9.3 The validation seal
- When a specialist's `validate` passes for a section, it returns `data.seal` ([seal.schema.json](council/schemas/seal.schema.json)). The interpreter **MUST** copy it, unchanged, into the section, and set its `status` to `validated`.
- **The seal input** is an object with exactly these members:
  - `council_seal`: `"0.2"`;
  - `section`: the section name;
  - `advisor_id`, `advisor_version` (the card's `version`) and `schema_version`;
  - `content`: the section's content;
  - `storehouse`: `{key: {revision, value_hash}}` for every key of the specialist's `needs_storehouse` present in the Storehouse, where `value_hash` is `"sha256:"` + the SHA-256 of the RFC 8785 canonical form of the value;
  - `inputs`: `{port: hash}`, the seal `hash` of the section each input port comes from.
- **`hash`** = `"sha256:"` followed by the lowercase hexadecimal SHA-256 of the UTF-8 bytes of the seal input serialized with the JSON Canonicalization Scheme ([RFC 8785](https://www.rfc-editor.org/rfc/rfc8785)). The seal also repeats `advisor_id`, `advisor_version`, `schema_version`, `storehouse` and `inputs`.

Seal input of `ode` ([seal-input.ode.json](council/examples/seal-input.ode.json)):

<!-- example: seal-input.ode.json -->
```json
{"council_seal": "0.2", "section": "ode", "advisor_id": "symbolic", "advisor_version": "0.2.0", "schema_version": "1",
 "content": {"equation": "dy/dx = -2*y", "initial": "y(0) = 1", "range": [0, 5], "points": 51},
 "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}}
```

Its canonical form is `{"advisor_id":"symbolic","advisor_version":"0.2.0","content":{"equation":"dy/dx = -2*y","initial":"y(0) = 1","points":51,"range":[0,5]},"council_seal":"0.2","inputs":{},"schema_version":"1","section":"ode","storehouse":{"precision":{"revision":1,"value_hash":"sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}}`, and the seal is:

<!-- example: seal.ode.json -->
```json
{"hash": "sha256:dde97f72d00742ba2e326748b6c42357fa545c396338404a539510cd07c18e03",
 "advisor_id": "symbolic", "advisor_version": "0.2.0", "schema_version": "1",
 "storehouse": {"precision": {"revision": 1, "value_hash": "sha256:4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"}}, "inputs": {}}
```

### 9.4 States
- The lead, without memory, **derives** each section's state from the recipe, in topological order:
  - no seal: `draft` (or `failed`, if the recipe says so);
  - the seal recomputed with the current content, the current versions of the directory, the current Storehouse revisions and values, and the current seals of its inputs differs from `seal.hash`, or one of its inputs is `draft`, `stale` or `failed`: **`stale`**;
  - the recipe says `failed`: `failed`;
  - otherwise `validated`, and **`ready`** when all its inputs are `ready` and it passes the structure and whole levels (section 10).
- `failed` is written by the interpreter when the specialist's `validate` rejects the section, or when the buildable level blames it. The lead **MAY** lower a state; it **MUST NOT** raise it beyond what the seals prove.
- **Cascade:** a change in a section changes its seal, so every section that takes it as input becomes `stale`; a change in a Storehouse key does the same for every section that used it. Nobody has to remember anything.
- **Nothing `stale` or `failed` is built** (`CNC-SEC-001` and `CNC-SEC-002`, exit code 1).

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> validated: specialist validate passes (seal)
  draft --> failed: specialist validate fails
  validated --> ready: inputs ready, structure and whole pass
  validated --> stale: content, Storehouse value, input seal or version changed
  ready --> stale: content, Storehouse value, input seal or version changed
  ready --> failed: buildable level blames the section
  stale --> validated: validated again (new seal)
  failed --> draft: the interpreter fixes the content
  ready --> [*]: built
```

## 10. Validation in four levels

| Level | Who | What | Errors |
|---|---|---|---|
| **Structure** | Lead | The recipe against its schema; each `content` against its section's schema (section 5; a standard JSON Schema validator, without domain knowledge); ownership; ports; types; Storehouse keys and types; no cycles | `CNC-OWN-*`, `CNC-DEP-*`, `CNC-STO-*`, with `path` |
| **Content** | Each specialist | Its section is right under the rules of its area, even when the structure is valid. On success, the seal | The specialist's own codes, with `path` |
| **Whole** | Lead | The seals match (section 9.4); what each section uses from another is what that one produces | `CNC-SEAL-001`, `CNC-SEAL-002` |
| **Buildable** | Lead, with the specialists | A **trial build** of the whole recipe in a temporary folder, by the same path as `build` except publishing (section 11) | `CNC-BLD-002`, saying which section, or which pair of sections, does not fit |

- The lead's `validate` **MUST** run the four levels, in this order, and **MUST** stop at the first level that fails. It returns `ok: true` only when the four pass, so the C5S-AP 1.0 guarantee holds: what the lead's `validate` accepts, its `build` builds.
- A specialist's `validate` and `try` check its section in a projection: `validate --input <projection> --section <name>` and `try --input <projection> --section <name> --at <JSON Pointer>`.

## 11. Building, verification and publication

### 11.1 Order and temporary folder
- `build --input <recipe> --out <folder>` of the lead first runs `validate` (section 10). Then it asks each specialist, **in series and in topological order**, to build its section: `build --input <projection> --section <name> --out <tmp>/<section>/`.
- `<tmp>` is a temporary folder; each implementation chooses its name and place, but it **MUST** be **on the same volume as `--out`**. Each specialist **MUST** write only inside `<tmp>/<section>/`.

### 11.2 Verification
- The lead checks that every declared output exists, and that no two sections would write the same final file (`CNC-BLD-001`, exit code 1): never "the last one wins". When everything passes, the build is **`verified`**.

### 11.3 Publication
- The lead moves the result into `--out` with an atomic rename on the same volume, following the C5S-AP 1.0 rules for commands that write. Then the build is **`committed`**.
- If anything fails, the lead deletes `<tmp>` and leaves `--out` untouched. If the build fails after `validate` accepted the recipe, it is a defect of an advisor (`CNC-BLD-003`, exit code 4).
- **`verified` is not the user's approval:** it means the technical contracts passed. The last word belongs to the user, in the interface.

### 11.4 Report and fixes
- `data` of the lead's `build` follows [build-report.schema.json](council/schemas/build-report.schema.json): `build` (`status`, `recipe_id`, `revision`, `fingerprint`), `report` (`order`, `sections_built`, `fixes_applied`, `polish_in_interface`) and `written` (C5S-AP 1.0).
- The lead and the specialists **MAY** apply only **technical fixes with a single correct answer** (a format, a broken reference, a name that must match a port). Choosing a value, a default or a style is a decision: it goes to the user, or it is a default the specialist declares in its `explain`. **Every fix MUST be in `fixes_applied`,** as `{section, path, before, after, reason}`.

<!-- example: build-report.committed.json -->
```json
{"build": {"status": "committed", "recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 5,
  "fingerprint": "sha256:25e8448014b9f1737016d4f5b2609848cacae44992fc0bc2bc482dcfc7df580f"},
 "report": {"order": ["ode", "chart"], "sections_built": ["ode", "chart"],
  "fixes_applied": [{"section": "chart", "path": "/sections/chart/content/axes/x", "before": "T", "after": "t",
                     "reason": "The axis name must match the label of the input port."}],
  "polish_in_interface": ["Legend colors"]},
 "written": [
  {"path": "out/ode/series.json", "kind": "section_output", "bytes": 1840, "sha256": "5f2b51ca2fdc5baa31ec02e002f69aec7f7d1cd4c6c1dbec1c03a3a5bf2e4b4e"},
  {"path": "out/chart/figure.svg", "kind": "section_output", "bytes": 9312, "sha256": "9c56cc51b374c3ba189210d5b6d4bf57790d351c96c47c02190ecf1e430635ab"}]}
```

### 11.5 `status`
- `status --input <recipe>` of the lead derives, from the recipe alone, the state of every section, the Storehouse keys still missing (with their `questions`), the suggested plan of specialists to visit (route steps) and a `summary` of at most 5 lines ([status.schema.json](council/schemas/status.schema.json)). It never writes.

<!-- example: status.stale.json -->
```json
{"recipe_id": "550e8400-e29b-41d4-a716-446655440000", "revision": 4,
 "sections": {"ode": {"status": "ready", "advisor_id": "symbolic"},
  "chart": {"status": "stale", "advisor_id": "plot", "reason": "user_lang changed from revision 1 to 2 after chart was validated."}},
 "storehouse_missing": [], "questions": [],
 "plan": [{"advisor_id": "plot", "command": "validate", "section": "chart"}],
 "summary": ["ode is ready.", "chart is stale: validate it again with plot.", "Then validate and build with the lead."]}
```

```mermaid
sequenceDiagram
  participant U as User
  participant I as Interpreter
  participant L as Lead
  participant S as Symbolic
  participant P as Plot
  I->>L: hello --user-lang es
  L->>S: hello
  L->>P: hello
  L-->>I: directory (available), Storehouse keys
  I->>L: status --input recipe
  L-->>I: storehouse_missing + questions
  I->>U: the shared questions, in one batch
  U->>I: answers
  I->>L: search "solve and plot"
  L-->>I: route matched: symbolic, then plot
  I->>S: explain, validate --section ode (projection)
  S-->>I: ok + seal
  I->>P: explain, validate --section chart (projection)
  P-->>I: ok + seal
  I->>L: validate --input recipe
  L->>S: validate (content)
  L->>P: validate (content)
  Note over L: structure, whole, trial build in a temporary folder
  L-->>I: ok
  I->>L: build --input recipe --out folder
  L->>S: build --section ode --out tmp/ode
  L->>P: build --section chart --out tmp/chart
  Note over L: verified, then atomic publication: committed
  L-->>I: report with fixes_applied and written
  I->>U: the report, in the user's language
```

## 12. Errors and recovery

- Every Council error appears in `diagnostics` as in C5S-AP 1.0, with `path` as a JSON Pointer into the recipe (for example `/sections/chart/inputs/series`), and `error` is the first one, with its `exit_code`.
- **A specialist that answers badly** (output that is not JSON, an envelope of another advisor or command, `ok: true` with content that breaks its own section schema, or an `ask_user` outside its scope) is an error with `path` to its section. The interpreter or the lead **MUST** retry **once**; if it fails again, it stops with `CNC-PRT-001`.
- **A missing specialist** when its section must be validated or built: `CNC-AVL-002`; nothing is built.

| Code | Severity | Exit code | When |
|---|---|---|---|
| `CNC-REG-001` | error | 2 | An `advisor_id` is not in the local registry: nothing is started |
| `CNC-REG-002` | error | 2 | A registry entry is not allowed: absolute path, `..`, a shell or unsafe arguments |
| `CNC-AVL-001` | warning | — | A specialist did not answer `hello`: `unavailable`, left out of routing |
| `CNC-AVL-002` | error | 6 (`retryable: false`) | The specialist of a section is missing when it must validate or build |
| `CNC-RTE-001` | warning | — | `route.status` is `uncovered` |
| `CNC-RTE-002` | warning | — | `route.status` is `ambiguous` and the choice is not the user's |
| `CNC-ASK-001` | error | 5 | `route.status` is `ambiguous` and the choice is the user's (`ask_user`) |
| `CNC-OWN-001` | error | 1 | A section is assigned to an advisor that does not own it |
| `CNC-OWN-002` | error | 8 | Two specialists claim the same section (installation defect) |
| `CNC-DEP-001` | error | 1 | A cycle between sections |
| `CNC-DEP-002` | error | 1 | An input comes from a section or port that does not exist |
| `CNC-DEP-003` | error | 1 | An output type is not accepted by the input |
| `CNC-STO-001` | error | 1 | A Storehouse key the lead did not define |
| `CNC-STO-002` | error | 1 | A Storehouse value does not match its type |
| `CNC-STO-003` | error | 8 | A specialist declares a lead key with another type (installation defect) |
| `CNC-STO-004` | error | 8 | A specialist declares a key the lead did not define (installation defect) |
| `CNC-SEAL-001` | error | 1 | A section without a seal (`draft`) when the lead validates or builds |
| `CNC-SEAL-002` | error | 1 | A seal does not match: the section is `stale` |
| `CNC-SEC-001` | error | 1 | `build` with a `stale` section |
| `CNC-SEC-002` | error | 1 | `build` with a `failed` section |
| `CNC-PRT-001` | error | 8 | A specialist answered badly twice |
| `CNC-BLD-001` | error | 1 | Two sections would write the same output file |
| `CNC-BLD-002` | error | 1 | The trial build failed: valid but not buildable (which section or pair) |
| `CNC-BLD-003` | error | 4 | `build` failed after `validate` accepted the recipe |
| `CNC-VER-001` | error | 3 | Incompatible version: a `council_recipe` or a protocol version the lead does not accept |

## 13. Security and confidentiality

- C5S-AP 1.0 sections 9 and 10 apply to every advisor of the Council.
- **Execution:** only what the local registry lists, without a shell or free arguments (section 4). The registry is installed with the application; no advisor can add to it.
- **Projection:** a specialist sees only its projection (section 7.4), so no area learns the content of another beyond its declared inputs.
- **Directory:** the lead reveals areas, keywords, exclusions, capabilities, ports, Storehouse keys and section shapes; never the inside of a specialist.
- **Seals:** they protect the session against mistakes (a section marked as validated that was not, or a change that went unnoticed); they are not signatures and do not protect against a dishonest interpreter.
- **Writing:** each specialist writes only inside its `<tmp>/<section>/`; only the lead publishes (section 11).

## 14. Determinism: the complete fingerprint

- The product depends only on: the protocol versions (C5S-AP and Council), the lead's application name and version, the version of every advisor and the `schema_version` of every section, the seal of every section (which covers its content, the revisions and value hashes of its Storehouse keys, and its inputs) and the value and revision of every Storehouse key (including the seed).
- **The build fingerprint** is `"sha256:"` + the SHA-256 of the RFC 8785 canonical form of the object `{"council_fingerprint": "0.2", "c5s_ap": "1.0", "app": {name, version}, "advisors": {advisor_id: version}, "schemas": {section: schema_version}, "sections": {section: seal hash}, "storehouse": {key: {value, revision}}}`. The same fingerprint **MUST** give the same product.
- The example report of section 11.4 carries the real fingerprint of [council-recipe.ready.json](council/examples/council-recipe.ready.json) with the lead `example-lead` 0.2.0.

## 15. Transport

- The Council uses the C5S-AP 1.0 transport: command line (REQUIRED) and MCP (optional), with the same envelope and `--user-lang` in every call, also to each specialist.
- **A persistent process mode is out of scope** until it is measured: the proof of concept measures the startup time of the processes, and only if it weighs more than 30 % of the total time is a persistent mode designed, as a separate extension.

## 16. Tests

**Acceptance tests** (each one is a case of the Council's contract test):

| # | Test | Expected result |
|---|---|---|
| 1 | Covered request | The lead finds the right specialist (`matched`) |
| 2 | Ambiguous request | It does not choose in silence (`ambiguous`) |
| 3 | Unknown request | `uncovered`, with an alternative |
| 4 | Wrong section with a valid shape | The specialist rejects it although the structure passes |
| 5 | Wrong dependency | The lead detects the incompatibility (`CNC-DEP-*`) |
| 6 | A section changes | Its dependents become `stale` |
| 7 | A Storehouse value changes | The sections that used it become `stale` |
| 8 | Missing specialist | An identifiable error, nothing built (`CNC-AVL-002`) |
| 9 | Failed build | No partial result is published; `--out` untouched |
| 10 | The same recipe again | The same fingerprint and the same product |
| 11 | Unauthorized execution | Rejected before any process starts (`CNC-REG-*`) |

**Deliberate integration test:** two sections that are valid one by one but incompatible together (each passes its specialist's `validate`) **MUST** be stopped by the lead before building, at the whole or the buildable level ("valid but not buildable" fails).

**Comparison with a single advisor:** the same bank of requests, with one advisor and with the Council. Measure: recipes built without intervention; errors caught only by the content level; errors caught only by the trial build; questions to the user (and repeated ones); calls; the interpreter's tokens; total time and the weight of process startup; revalidations caused by `stale`. The Council is worth keeping only if it clearly wins on at least one of these without losing much on the others.

## 17. Adoption: from one advisor to a Council

1. **Split by contracts, not by count:** give a specialist only an area with its own rules and its own section shape.
2. **Keep one executable at first** (`--advisor <id>` in the registry), to measure the Council without the cost of distributing processes; separate one or two specialists later, and measure again.
3. **Write each specialist's card:** `capabilities`, `needs_storehouse` and `sections` (per section: `schema_version`, `section_schema_hash`, `inputs`, `outputs`), and its `explain --schema <section>`.
4. **Write the lead:** the Storehouse keys, routing, `status`, the four validation levels, the build and publication.
5. **Implement the seal** with RFC 8785 and check it against [seal-input.ode.json](council/examples/seal-input.ode.json) and [seal.ode.json](council/examples/seal.ode.json).
6. **Install the local registry** next to the lead.
7. **Pass the C5S-AP 1.0 contract test** with every advisor, and the acceptance tests of section 16.

## Out of scope / future work

- **Not in 0.2:** third-party specialists, intermediate leaders, communication between specialists, parallel execution, a persistent mode, caches and automatic resumption.
- **Rejected:** memory in the lead's process (only a `request_id` to correlate logs is allowed); replacing a failed section with a default; automatic fixes that choose a value; intercepting the Storehouse at the lead; an immutable seed; scores in routing; a command to compact large recipes; MCP's tool list as the directory.
- **Later:** a SHA-256 of each executable in the registry; a `revise` command for changes of mind (meanwhile, seals and `stale` cover it); compatibility by semantic version; a `route_log` inside the recipe for debugging; recipes in YAML (0.2 defines JSON only).

## Open questions

None in this revision. Comments and new questions go to the repository's *issues*.

## Appendices

- JSON Schemas: [council/schemas/](council/schemas/) (registry, directory card and directory, route, recipe, Storehouse entry, seal, `status`, build report). They reuse [schemas/1.0/](../schemas/1.0/) through `$ref`.
- Examples: [council/examples/](council/examples/), with a complete recipe, its projection, a ready recipe and its build report.
- Check: [council/check_examples.py](council/check_examples.py) and [council/README.md](council/README.md).
- Diagrams: the session (section 11) and the states of a section (section 9.4).
