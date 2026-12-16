# Roadmap

What comes after C5S-AP 1.0 and the Council of advisors 0.2.1. Nothing here is part of the protocol yet; each item will be specified, implemented in a real advisor and measured before it enters a version. Comments and proposals go to the repository's *issues*.

## C5S-AP 1.1
- **Multi-round creation sessions** (main theme): build a first version, open it in the application, and keep improving the same product round by round from its recipe, until the user finalizes. See [research_lab/multi-round-sessions.md](research_lab/multi-round-sessions.md).
- **Session trace (optional extension, planned):** a format for recording a session so a viewer can monitor it. Working in Ixim Studio and K'awex; it will be specified after field testing. See [research_lab/session-viewer.md](research_lab/session-viewer.md).
- **`unknown` in `can`:** a third answer, for when the advisor cannot tell yet, besides yes and no.
- **CJK and UTF-8 over MCP:** a note on the size cost of ASCII escaping (`\uXXXX`) for Chinese, Japanese and Korean text, and when an MCP transport may send UTF-8 directly.
- **A Full reference advisor:** an example at the Full level (`validate`, `build`, `sample`, atomic writes, `data.written`, exit code 7, `ask_user`) next to the Core one.

## Council of advisors 0.3
- **Artifacts between specialists:** a port name in `data.written[]`, and `--port-in <port>=<path>` in a specialist's `validate`, `try` and `build`, so a downstream specialist can read what an upstream one built.
- **Helper commands of the lead,** so the agent never copies hashes, increases revisions or trims projections by hand (for example: set a Storehouse value, put a section, call a specialist with its projection and seal).
- **Reuse the trial build:** `validate` builds and verifies a stage identified by its fingerprint, and `build` publishes it if nothing changed.
- **Seal over the port output:** a cosmetic change in an upstream section (a note, a label) should not make every downstream section `stale`.
- **`build` never changes anything:** every technical fix is proposed by `validate` as a suggestion, so the recipe, the seals and the fingerprint always match.
- **Stronger types and a safer registry:** an optional `value_schema` for Storehouse keys, a shared RFC 8785 library recommendation for floating point numbers, and an optional `sha256` of each executable in the registry.

## Horizons (ideas, not commitments)
- Coherent variants of the same work.
- External assets referenced by a draft.
- Patches over existing projects, instead of always building a new one.
- Read-only local context (for example, a folder the user points to).
- Asynchronous jobs for work that takes minutes.
- Experiments and open ideas around C5S-AP: [research_lab/](research_lab/).
- Synthetic sessions: verified advisory sessions as datasets for evaluating and training AI agents (exploratory idea). See [research_lab/synthetic-sessions.md](research_lab/synthetic-sessions.md).

## What C5S-AP does not try to be
Live session state, mandatory daemons, undo and redo, real-time interactive editing, cloud accounts or telemetry. See "Is C5S-AP right for my software?" in the [README](README.md).
