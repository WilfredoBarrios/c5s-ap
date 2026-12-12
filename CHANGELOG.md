# Changelog

## Council of advisors · draft 0.1 · 2026-12-11
- Council of advisors, draft 0.1 (experimental, not part of 1.0): `extensions/council-of-advisors.md` (en, es).

## 1.0 · 2026-12-09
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
