# AGENTS.md · for AI agents that open this repository

This file is for **you, the agent**, while you work with the c5s-ap repository. It has two separate parts: pick the one that matches your task.

> Not to be confused with [templates/AGENTS.md](templates/AGENTS.md): that one is a **template for the adopting application**, which its users' agents read to use that application's advisor. This file is about implementing or maintaining the protocol.

---

## Part 1 · If you are implementing C5S-AP in another software

Your user gave you this repository (or the path to their fork) and wants their software to have a C5S-AP advisor.

### Reading order
1. [README.md](README.md): what C5S-AP is, the two modes and whether it fits.
2. The guide of the mode you choose: [guides/single-advisor.md](guides/single-advisor.md) (almost always) or [guides/council.md](guides/council.md). The guide is your step-by-step plan; it links each step to the specification.
3. The specification, section by section as the guide sends you: [spec/c5s-ap-1.0.md](spec/c5s-ap-1.0.md). It is the normative text; when a guide and the specification disagree, the specification wins.
4. As you implement: [examples/minimal-advisor/](examples/minimal-advisor/) (Core), [examples/full-advisor/](examples/full-advisor/) (Full), [examples/mcp-bridge/](examples/mcp-bridge/) (generic CLI-to-MCP bridge), [schemas/1.0/](schemas/1.0/), [templates/](templates/) and [contract-test/](contract-test/).

You do not need [asking-skills.md](asking-skills.md) to implement the protocol; it explains the idea behind it.

### Deciding the mode and explaining it to your user
- Look at the software first: what it produces, what its project or configuration file is, which rules can be checked without the interface, and whether it is one product or several independent modules with their own teams.
- Recommend **Single Advisor** unless the software really is a suite of independent modules connected by ports (see "Which one do I need?" in the README). If C5S-AP does not fit, say so: "Is C5S-AP right for my software?" in the README.
- Explain it to your user in plain words, in their language, in 3 to 6 lines: what the advisor will do for their users, which mode and why, and what they will need to provide (the interface texts, the rules, a draft format). Do not use protocol jargon with them.

### What to deliver
1. **The advisor:** a windowless console program next to the application, at the conformance level you agree with your user (Core first, then Full), following the mode's guide.
2. **A skill or wrapper per agent** the user cares about, from [templates/](templates/) and the table in the Single Advisor guide.
3. **A proposal for an in-app skill installer** ("Connect your AI"), described in the Single Advisor guide. It is a recommendation: propose it, do not impose it.
4. **The contract test passing** against the built executable ([contract-test/](contract-test/)), plus the application's own confidentiality checks (specification section 9).
5. A short report for your user, using the final checklist of the guide.

### What to ask your user, and what not
- **Ask** only what you cannot find in the code: which interface languages the application ships, which agents their users use, the target conformance level, the error prefix (check [ADOPTERS.md](ADOPTERS.md)), and anything the application must never reveal.
- **Do not ask** what the code or this repository answers: the protocol rules, the envelope, the exit codes, the file formats. Decide sensible defaults, and list the decisions you took in your report.
- Ask at most one or two questions at a time, with options.

---

## Part 2 · If you are modifying this repository

These rules keep the published protocol consistent.

- **The normative meaning of 1.0 does not change without a new version.** Clarifications, examples and optional additions are fine; a changed MUST is a new version, with a CHANGELOG entry.
- **Every document exists once.** Guides refer to sections of the specification instead of copying them. English is the reference; each `.md` has its `.es.md` with the same content.
- **JSON examples:** ASCII only, no BOM, valid against their schemas. JSON blocks in the specification are preceded by `<!-- schema: <name> -->`; in the Council document by `<!-- example: <file> -->` or `<!-- schema: <name> -->`.
- **Checks that must pass before every commit:**
  - `python schemas/1.0/check_schemas.py`
  - `python extensions/council/check_examples.py` (needs `jsonschema`; see [extensions/council/README.md](extensions/council/README.md))
  - `python examples/minimal-advisor/test_minimal_advisor.py` (the contract test against the minimal Core advisor)
  - `python examples/full-advisor/test_full_advisor.py` (the contract test against the Full reference advisor)
  - `python examples/mcp-bridge/test_mcp_bridge.py` (the stdio MCP bridge tests over Core and Full advisors)
  The same checks run in continuous integration on every push and pull request.
- **Public repository:** only what an adopter needs. No internal documents of any adopter, no other products named as competitors, no release dates.
- Visible changes go to [CHANGELOG.md](CHANGELOG.md); plans to [ROADMAP.md](ROADMAP.md).
