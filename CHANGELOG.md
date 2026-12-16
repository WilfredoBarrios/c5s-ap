# Changelog

## 1.0.0 · 2026-12-16
First archived release of C5S-AP 1.0.
- **The 1.0 core,** corrected after an external technical review: the envelope, the commands, the cards, errors and exit codes, languages, confidentiality and conformance levels (Core, Full, Full + MCP).
- **`about` is optional at every level:** commercial and enterprise adopters do not have to expose `about` or link to this repository in user-facing output; the contract test validates `about` when implemented and accepts exit code 2 when omitted.
- **Channel-agnostic Interpreter:** clarified in the specification, README, *Asking Skills* and Single Advisor guide that the same advisor can serve both external agents (CLI or MCP) and an embedded in-app assistant without duplicating domain rules or validators.
- **`--ui-lang`:** the terms the advisor gives follow the language of the user's screen, not only the language of the conversation.
- **Two modes with their guides:** Single Advisor (start here) and Council of Advisors.
- **Runnable reference implementations (MIT, standard-library Python):** Core minimal advisor (`examples/minimal-advisor/`), Full reference advisor (`examples/full-advisor/` covering `search`, `can`, `draft`, `try`, `validate`, `build`, `sample`, `ask_user`, atomic writes and exit code 7), and a generic CLI-to-MCP stdio bridge (`examples/mcp-bridge/`).
- **`AGENTS.md`** for AI agents that open the repository: how to implement C5S-AP in other software and how to maintain this repository.
- **Council of advisors 0.2.1** as an optional extension, still a draft and not part of 1.0.
- **Continuous integration** on Linux and Windows: the schema check, the Council check, the Core and Full contract tests, and the stdio MCP bridge tests.
- **`ROADMAP.md`:** what is planned for 1.1, the Council 0.3 and later.
- **`research_lab/`:** experiments around C5S-AP that are not part of the specification (multi-round sessions, session viewer, skill installer, synthetic sessions).

## Council of advisors · draft 0.2.1
Fixes from an external review of 0.2 (the formats of the seal, the recipe and the fingerprint do not change, so the example seals stay the same):
- **Directory card:** `sections: {"<section>": {schema_version, section_schema_hash, inputs, outputs}}` replaces `owns`, `section_schema`, `schema_version`, `inputs` and `outputs`, so a specialist that owns several sections declares the ports and the schema of each one. `sections` needs at least one entry. The lead's directory says `council: "0.2.1"`.
- **Small `hello` of the lead:** the card carries only the hash and the version of each section schema; the full schema comes from the specialist's `explain --schema <section>`.
- **Storehouse answers:** the answer to a shared question goes to `/storehouse/<key>/value`, each option may carry `value` with the key's real type, and the lead converts an `id` to that type or rejects it with `CNC-STO-002`.
- **Build first:** the lead fills keys that have a good default (`from: "lead"`, listed in `status.storehouse_defaults`), and `status` asks only for the keys without one.
- `check_examples.py` checks the schema hashes, ownership, each section content against its schema and the typed answers.

## Repository entry for humans and AI agents
- README (en, es) reorganized: what C5S-AP is, the two modes (Single Advisor, start here; Council of Advisors, optional extension), which one you need, whether C5S-AP fits your software, privacy, and the index with the Council at the end.
- New `AGENTS.md` for AI agents that open the repository: how to implement C5S-AP in other software, and how to maintain this repository.
- New guides: `guides/single-advisor.md` and `guides/council.md` (with Spanish versions).
- Continuous integration on Linux and Windows: the schema check, the Council check and the contract test against the minimal advisor.

## C5S-AP 1.0 · privacy note
- Section 10: the advisor uses no network, but the interpreter sees what the agent sends it; for full privacy, combine the advisor with a local model.
- New `ROADMAP.md`: what is planned for 1.1, the Council 0.3 and later.

## Council of advisors · draft 0.2 · 2026-12-12
Draft 0.2 (experimental, not part of 1.0) rewrites the Council after an external technical review:
- Normative language (RFC 2119 / RFC 8174), C5S-AP 1.0 inherited without repeating it, and two profiles: Lead and Specialist (Core plus `validate`, `try` and `build` of its own sections), which fixes the 0.1 conformance contradiction.
- Advisors are logical units with an opaque `advisor_id`, run only from a local registry installed with the application: no shell, no free arguments; availability in the lead's `hello`.
- Ownership (`owns`), capabilities and typed ports (`inputs`, `outputs`) are separate in the directory card.
- Routing in `data.route` (`matched`, `ambiguous`, `uncovered`, with several steps); `next` keeps its 1.0 meaning.
- A recipe with `recipe_id`, `revision`, section states, ports and a projection per specialist; a typed Storehouse with revisions, shared questions in one batch and `needs_storehouse`.
- A validation seal (SHA-256 over RFC 8785) that makes dependent sections `stale` by itself; four validation levels, including a trial build.
- Serial build in a temporary folder, `verified` and `committed`, atomic publication and a report with `fixes_applied`; a reproducible fingerprint; `CNC-` error codes with their exit codes.
- New: JSON Schemas, examples and `check_examples.py` in `extensions/council/` (MIT).
- Adjusted: Storehouse key names are identifiers defined by the lead (a specialist declaring an undefined key is `CNC-STO-004`; meaning texts are not compared), and the seal also records a hash of each Storehouse value it used.

## Council of advisors · draft 0.1 · 2026-12-11
- Council of advisors, draft 0.1 (experimental, not part of 1.0): `extensions/council-of-advisors.md` (en, es).

## 1.0 · corrected 2026-12-12 (not yet released)
- Adjustment: `ask_user.answer` is now required (MUST), and the new warning `C5S-LANG-002` says when the requested language is not available.
- Clarifications before the release:
  - `user_terms` follow the interface the user sees, not the conversation. Optional `--ui-lang <tag>` in every command; without it, the advisor MAY read the language configured in its own application, and otherwise uses `--user-lang`. `hello.data.ui_lang: {requested, used, source}` (optional in the `hello` schema) and the new warning `C5S-LANG-003`. An advisor without `--ui-lang` is still conformant.
  - `hello` returns the full dictionary of the terms the advisor uses in its responses, not every string of the interface.
  - The contract test checks `--ui-lang` when `hello` reports `ui_lang`, and exit code 7 also for `preview`. The minimal advisor accepts `--ui-lang`.

Version 1.0 incorporates an external technical review, before its archived release. Main changes:
- Normative language: a Terminology section (RFC 2119 / RFC 8174; DEBE, NO DEBE, DEBERÍA, PUEDE in Spanish), and every example marked as non-normative.
- The `validate` guarantee: what `validate` accepts, `build` and `sample` build (with a minimal generation rehearsal), and the draft state diagram.
- `diagnostics` in the envelope for every error and warning; `error` is the first error and carries `exit_code`; `path` is a JSON Pointer.
- Exit codes by responsibility: 4 is a defect of the advisor, 6 an environment failure with `retryable`, 8 an unclassified defect with `support_id`.
- Encoding: ASCII-only JSON output, no BOM, validated UTF-8 input (`C5S-ENC-001`), `--input <file>` recommended on Windows.
- The user's language travels in every call: `--user-lang` (BCP 47, with fallback), `C5S_USER_LANG`, and the `C5S-LANG-001` warning; `user_terms` with `hash`, complete only in `hello`.
- One rule for commands that write: `--out <folder>`, `--overwrite`, atomic writes and `data.written`.
- A complete `ask_user` (with `answer`, `multiple`, `allow_other`), rules for `next`, sizes in bytes, p95 times and paging.
- Versions and extensibility: `c5s_ap_supported`, `draft{}`, `capabilities_hash`, `draft_version` in card examples; clients ignore unknown fields.
- MCP specified (`inputSchema`, `outputSchema`, `structuredContent`, `isError`, `guide` as a tool, annotations, elicitation).
- Confidentiality and security: names the user wrote are not secrets, the seeded-draft test, untrusted content, declared limits (`C5S-LIM-*`) and a threat model; the wrapper minimum, with `guide` winning over the wrapper; an annex for evaluations with real agents; known adoptions moved to a non-normative annex.
- New: JSON Schemas (`schemas/1.0/`, MIT), a minimal Core advisor (`examples/minimal-advisor/`, MIT), the contract test extended to the new rules, and the templates updated.

### 1.0 · first draft · 2026-12-09
- First publication of the C5S-AP specification (en, es).
- Pattern document: *Asking Skills* (en, es).
- Wrapper templates: `SKILL.md`, `AGENTS.md`, MCP configuration, `about` response.
- Voluntary adopters registry.
- Generic contract test (`contract-test/`, MIT), with an English README.
- Roles named in section 1 of the specification: user, interpreter (the AI agent), advisor (the console binary), interface and optional runner, with their relationship rules and two Mermaid diagrams (also in the READMEs). "Query gate" is now "advisor". No command, envelope field or exit code changed.
- New subsection 1.1 *How a session works* (three layers and seven moments, with the session diagram), and *Asking Skills* aligned with the role names (advisor, interpreter, interface).
- Review before publication:
  - `ADOPTERS.md`: every application is listed as *In development* (no availability or release dates).
  - README, *Asking Skills* and the specification now point to `contract-test/` instead of announcing it for later.
  - English specification: added the sentence that C5S-AP is not the Coding5s framework, as in the Spanish version.
  - `LICENSE` and both READMEs: `contract-test/` is MIT, like `templates/`.
  - Added a minimal `.gitignore`; a local helper script is no longer part of the repository.
