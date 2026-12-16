# Single Advisor guide: implement C5S-AP in your software

> *Versión en español: [single-advisor.es.md](single-advisor.es.md)*

**Start here.** This is the main path to adopt C5S-AP: one application, one advisor. A developer, or an AI agent working for one, can follow it from start to end. The guide is non-normative: the rules are in the [C5S-AP 1.0 specification](../spec/c5s-ap-1.0.md), and each step points to the section it applies. If the guide and the specification disagree, the specification wins.

If your software is a suite of independent modules with their own rules, read this guide first and then the [Council of Advisors guide](council.md).

## Is C5S-AP right for my software?

- **Ideal fit:** software that builds or validates drafts, projects, plans or configurations with rules it can verify. The whole cycle (draft, `validate`, `build`, polish in the interface) fits as it is.
- **The quick test:** does your software save a project or configuration file that the user opens again? Then the whole cycle fits, even if the editor is drag and drop.
- **Partial fit:** live editors with heavy content and no saved project file, or systems over a live database. Use the core of the protocol (`explain`, `can`, `user_terms`, and `validate` over a facade, a small description of the change checked with the same rules) without forcing the whole cycle.
- **What C5S-AP does not try to be:** live session state, mandatory daemons, undo/redo, real-time interactive editing, cloud accounts or telemetry ([section 15.5](../spec/c5s-ap-1.0.md#155-out-of-scope-in-10)).

## Step 1. Analyze the application

Write the answers down before you code; every later step uses them.

1. **What does it produce?** The final result and who produces it: the interface or a runner, never the advisor ([section 1](../spec/c5s-ap-1.0.md#1-roles)).
2. **What is its draft?** The thing the user opens and polishes: a project, plan, blueprint, recipe or configuration. If the application already saves one, it is the best candidate, because the interface opens it without conversion.
3. **Which rules can it check without the interface?** List the validations that live in the engine or the data model. They become `validate`, the error codes and the `rules` of each card. A rule that lives only in a dialog's code has to move where the advisor can call it too, because `validate` uses the same validator as the interface ([section 6.5](../spec/c5s-ap-1.0.md#65-the-validate-guarantee)).
4. **Where do the interface texts come from?** Find the language files. Generate `user_terms` and each card's `ui.where` from them, so the agent quotes exactly what the user sees ([section 4.4](../spec/c5s-ap-1.0.md#44-user_terms)).
5. **What must it never reveal?** Write the deny list now ([section 9](../spec/c5s-ap-1.0.md#9-confidentiality-what-an-advisor-may-say)). The confidentiality test uses it from the first build.

## Step 2. Design the draft and its version

- A text format the agent can write and read, with its version declared in `hello.data.draft` ([section 14](../spec/c5s-ap-1.0.md#14-versioning)).
- Use the names the user writes (tables, fields, steps), never internal identifiers. Why: errors point into the draft with paths built from those names ([section 5.1](../spec/c5s-ap-1.0.md#51-the-error-object)).
- Prefer explicit values, with the defaults documented in the cards. Why: what is not in the draft cannot be validated or changed by the user later.
- Bump the version when an existing field changes meaning, and keep the old one accepted (and deprecated) for a while. Why: an agent may still write the format it learned in an earlier session.
- Teach it with `draft format` and `draft example` ([section 6.6](../spec/c5s-ap-1.0.md#66-command-contracts)).

## Step 3. Implement the commands, Core first

Start from the [minimal advisor](../examples/minimal-advisor/), reach **Core**, pass the contract test (step 9), and only then go for **Full** ([section 15.1](../spec/c5s-ap-1.0.md#151-conformance-levels)). What each command returns is in [section 6.1](../spec/c5s-ap-1.0.md#61-general-commands); the table lists the typical mistakes.

| Level | Command | Typical mistakes |
|---|---|---|
| Core | `hello` | Loading the engine to answer; returning every interface string instead of the terms the advisor uses |
| Optional | `about` | Offering it unprompted if implemented ([section 16](../spec/c5s-ap-1.0.md#16-when-the-user-asks-how-does-this-work)) |
| Core | `guide` | Leaving method rules in the skill instead of here; forgetting `--user-lang` in every call |
| Core | `capabilities` | Topics named after internal modules instead of interface areas |
| Core | `explain` | Hand-written examples that never ran; `rules` that describe mechanisms ([section 7](../spec/c5s-ap-1.0.md#7-the-card-explain)) |
| Full | `search` | Long result lists; matching only English intents |
| Full | `can` | A "yes" with nothing behind it; a "no" without `alternative` |
| Full | `try`, `validate` | Stopping at the first problem; a validator different from the interface's |
| Full | `build`, `sample` | Treating `--out` as a file name; leaving half-written files on failure |
| Full | `draft format`, `draft example` | Examples in an old draft version |

**Cards verified at build time.** When you build the application, run every card example through the real engine, store its `result_excerpt`, set `verified: true` only if it passed, and fail the build otherwise. Why: section 7 requires verified examples, and preparing them at build time keeps `explain` fast (step 5).

**`can` never says "yes" without a verified example.** Back every `yes` with a card example or a draft example that passed `validate`; without one, answer `partial` or `no` with an `alternative`. Why: the agent takes a "yes" as a promise and builds on it.

**`validate` keeps its guarantee.** What it accepts, `build` and `sample` build ([section 6.5](../spec/c5s-ap-1.0.md#65-the-validate-guarantee)). Add property-based tests with random drafts. Why: if `build` rejects what `validate` accepted, the agent loops or gives up.

**Commands that write** take `--out <folder>` and `--overwrite`, and exit with code 7 when they would overwrite ([section 6.4](../spec/c5s-ap-1.0.md#64-commands-that-write)). Why: the agent asks the user before replacing anything.

**Software that does not produce data.** Some words of the specification come from its first adopter, which builds datasets: "a <thing> of X" (section 13), the generation rehearsal of `validate` (section 6.5) and `sample`. Read them for your result: "a <thing> of X" is "a timetable for grade 7", "a report of sales", whatever your software makes; the rehearsal and the sample are the smallest real unit of your result (one day of a timetable, one page, one solver run on one group). What matters is the guarantee: what `validate` accepts, `build` builds. `build` writes the project file the user opens in the interface; it does not have to run your whole solver. If the draft cannot be solved (an infeasible timetable, for example), say so in `validate` with a diagnostic and a concrete suggestion, or leave the solving to the interface and say that in the closing.

**Real data.** The wrapper rule about the user's real data (section 13) is for applications made for fictitious content. If your software works with real data by nature (a timetable has real teachers), leave that rule out of your wrapper and tell your users that the agent sees what it handles.

**A concrete suggestion in every error:** "Use one of: Clothing, Home, Toys", not "Invalid value" ([section 5.1](../spec/c5s-ap-1.0.md#51-the-error-object)). Why: the agent fixes the draft from the suggestion alone; a vague one costs a round trip or an invented fix.

**`user_terms` in the language of the interface the user sees** ([section 8](../spec/c5s-ap-1.0.md#8-languages)). Accept the optional `--ui-lang`; without it, the advisor may read the language configured in its own installed application, and otherwise falls back to `--user-lang`. Report `hello.data.ui_lang` with `requested`, `used` and `source`, and add `C5S-LANG-003` when the requested interface language is missing. Why: the user looks for the buttons on their screen, not in the language of the conversation. Example: the advisor of Ixim Studio accepts `--ui-lang` and, without it, reads the language set in Ixim Studio's own settings; a user who talks in Spanish but has Studio in English gets the button names in English ("Add Field").

**A sample the agent can check without code.** Give `sample` options of your own to return one table or some columns, for example `sample --table <table> --fields a,b` ([section 15.3](../spec/c5s-ap-1.0.md#153-prefixes-and-extensions)). Why: the agent checks the sample with the advisor instead of writing its own code to read files.

## Step 4. The principle and the golden rule

The skill carries only how to reach the advisor and the golden rule; the method lives in `guide` ([section 13](../spec/c5s-ap-1.0.md#13-agent-wrappers) and [section 6.6](../spec/c5s-ap-1.0.md#66-command-contracts)). Two things are already norms in 1.0: nothing goes into the result unless the advisor confirmed it ([section 1](../spec/c5s-ap-1.0.md#1-roles), rule 4), and the final result comes from the interface or the runner (rule 9). The rest is our recommendation for `guide`, with its reason:

- **The draft is made with the advisor and finished in the interface.** Why: the advisor does the heavy, verifiable part; the user's taste and final checks belong to the screen they know.
- **The agent works with the application and never replaces it with its own programs:** not to create the data or the draft, nor to read, check or touch them up. Why: its own code skips validation, cannot be polished in the interface, and assumes behavior the installed version may not have.
- **Edit the draft with the agent's file-editing tools,** never from the console with `sed`, `echo` or heredocs. Why: shells quote and re-encode text ([section 3.3](../spec/c5s-ap-1.0.md#33-encoding)) and damage non-ASCII values silently.
- **Build first, ask later.** Reach a valid draft with good defaults, then ask only what comes back as `ask_user` ([section 4.2](../spec/c5s-ap-1.0.md#42-ask_user)), in one message. Why: the user answers better in front of something concrete, and many questions disappear.
- **Test before saying something cannot be done:** `search`, `explain`, and a small test draft with `validate`. Why: the agent's memory of the software is older than the installed version.
- **Close with three things:** what was done; what is left to finish in the interface, with its path there quoted with `user_terms`; and the decisions the agent took, so the user can change them.

## Step 5. Performance

- Keep the heavy engine out of the query commands (`hello`, `about`, `guide`, `capabilities`, `explain`, `search`, `can`): they answer from data prepared at build time. Only the commands that test or build load it. Why: the agent calls many times per session.
- Measure the p95 of `hello` and `explain`, warm, on the packaged executable ([section 3.1](../spec/c5s-ap-1.0.md#31-command-line-required)). The contract test reports it, and warns above 300 ms.

## Step 6. Package the advisor

- A console executable with no windows ([section 3.1](../spec/c5s-ap-1.0.md#31-command-line-required)), installed with the application and with its version. Why: it answers for what is installed ([section 2](../spec/c5s-ap-1.0.md#2-principles), principle 1).
- Put it next to the application. The skill finds it by that known install path, or the installer writes the path into the skill (step 8). Do not add it to PATH. Why: running agents only see PATH changes after a restart, another version earlier on PATH could answer, and the user did not ask to change their system.
- If you offer MCP, it is the same executable with `mcp` ([section 3.2](../spec/c5s-ap-1.0.md#32-mcp-recommended)), or you can wrap any CLI advisor immediately with the generic bridge in [examples/mcp-bridge/](../examples/mcp-bridge/).

## Step 7. The skill for each agent

Copy from [templates/](../templates/) and adapt; do not write the skill from scratch. Its `description` names the application and C5S-AP, and says when to activate ([section 13](../spec/c5s-ap-1.0.md#13-agent-wrappers)). The skill version goes in `metadata`.

| Agent | Global skill | Project skill | Header | Advisor path on Windows | Particularities | Docs |
|---|---|---|---|---|---|---|
| Claude Code | `~/.claude/skills/<name>/SKILL.md` | `.claude/skills/<name>/SKILL.md` | `name`, `description`, `license`, `metadata.version`. No `allowed-tools` | bash: `"$LOCALAPPDATA/<path>/<advisor>.exe"`; PowerShell: as Codex | A personal skill with the same name shadows the project's one | [Skills](https://code.claude.com/docs/en/skills) (verify before implementing) |
| Codex | `~/.agents/skills/<name>/SKILL.md` (not in `.codex`) | `.agents/skills/<name>/SKILL.md` | Same as Claude Code | `& "$env:LOCALAPPDATA\<path>\<advisor>.exe" hello --user-lang es` | Its sandbox limits where the advisor can write: put `--out` inside the project | [Build skills](https://learn.chatgpt.com/docs/build-skills) (verify before implementing) |
| Antigravity | `~/.gemini/config/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md`, like Codex | Same as Claude Code | As Codex | The project folder is the same as Codex's, so one file serves both | [Skills](https://antigravity.google/docs/skills.md) (verify before implementing) |
| Generic | Depends on the agent | `AGENTS.md` with a block between markers ([template](../templates/AGENTS.md)), or MCP ([template](../templates/mcp.json)) | None | The form of the shell the agent uses | Agents that read project instructions or MCP | [Section 13](../spec/c5s-ap-1.0.md#13-agent-wrappers) |

- **Header:** leave out `allowed-tools` and any field that grants permissions. Why: the user, not the skill, decides what the agent may run.
- **Windows paths:** PowerShell does not expand `%LOCALAPPDATA%` (that is `cmd` syntax). Use `$env:LOCALAPPDATA`, and the call operator `&` to run a quoted path. Test the line in the shell the agent really uses.
- **Shadowing:** a personal skill with the same name can hide the project's one. Use a distinctive name, and remove personal skills when you evaluate (step 9).
- Agents change their folders and formats: check the official docs before you implement.
- **Embedded in-app assistant:** if most of your users work only in the graphical interface and never install external CLI agents, your application can still use C5S-AP—an embedded assistant panel (using a user-configured API or local model) acts as the Interpreter ([section 1](../spec/c5s-ap-1.0.md#1-roles)) calling the exact same advisor binary, so you maintain one source of truth for both channels.

If you cannot open those pages (no web access), use the paths of the table, and tell your user that they are not verified for the agent versions they have.

## Step 8. Offer an in-app installer ("Connect your AI")

A recommendation, not part of the protocol. Why: most users do not know where skills go, and the application knows where its advisor is.

- **A dialog with one row per agent:** Claude Code, Codex, Antigravity and Custom.
- **Detect without running anything:** look for each agent's folders and its programs on PATH. Show "Detected (probable)" when only a folder exists. Why: starting an agent can open a session, ask for a login or take long.
- **"View the skill…"** shows the text and its difference against the installed one.
- **Install, Update and Remove,** always with a backup copy, never touching other files or other skills.
- **Versions and hashes:** every change of the skill text changes its version, and the installer recognizes the hashes of every version it published. Why: otherwise an old official skill looks "changed by hand" and cannot be updated. Example: Ixim Studio keeps a revision number in the skill and the list of hashes of its published versions for its "Update" button.
- **"Replace…"** with confirmation, only when the installed skill really was changed by hand.
- **"Custom":** the user picks the format (generic skill, Claude Code skill, `AGENTS.md` with a block between markers, or an MCP configuration only to copy), the path style and the folder.
- **Automated tests only with fake folders,** never the developer's real agent configuration. Why: a wrong test can delete real skills.

## Step 9. Check

- **Contract test** ([contract-test/](../contract-test/README.md)): run it with `subprocess_runner` on the packaged executable, not on your sources, with a seeded draft and a draft that must fail at Full. Why: the agent gets the executable's real bytes and startup time. Fix every problem and read the warnings (size, p95). Add your own tests ([section 12](../spec/c5s-ap-1.0.md#12-conformance-how-to-know-an-application-complies)).
- **Evaluation** with a bank of requests (positive, negative and ambiguous) in an isolated environment: a clean agent profile with no personal skills, only yours installed. Why: personal skills and memories change what activates. [Annex A](../spec/c5s-ap-1.0.md#annex-a-evaluation-with-real-agents) sets the minimums of a published evaluation. Measure at least:

| Metric | Passes when |
|---|---|
| Activation | The skill activates on positive requests and stays quiet on negative ones |
| Valid drafts | The draft passes `validate` and opens in the interface |
| No own programs | The agent wrote no code to create, read, check or touch up the data or the draft |
| Questions to the user | Few, with real options, only what had no good default |
| `user_terms` | The interface names match the language of the user's screen |
| Closing | It says what is left to finish in the interface, with its path |

## Step 10. Add yourself to ADOPTERS.md

Open a pull request with one row in [ADOPTERS.md](../ADOPTERS.md), after checking that your error prefix is free.

## Optional tools for developers

A log format to monitor sessions (the `trace` extension) is in preparation.

## Final checklist

Go through it and report each item to your user as done, not done or not applicable.

- [ ] The analysis is written: result, draft, checkable rules, language files, deny list.
- [ ] The draft has a version declared in `hello.data.draft`.
- [ ] Core passes the contract test; then Full passes it, if declared.
- [ ] Every card example is verified at build time with the real engine.
- [ ] `can` answers "yes" only with a verified example; every "no" has an alternative.
- [ ] What `validate` accepts, `build` and `sample` build.
- [ ] Commands that write use `--out` and `--overwrite`, and exit with 7 instead of overwriting.
- [ ] Every error has a specific code, its cause and a concrete suggestion.
- [ ] `user_terms` follow the interface language (`--ui-lang`, application settings, then `--user-lang`).
- [ ] The agent can check a sample through the advisor, without its own code.
- [ ] `guide` carries the method: advisor first, interface last, no own programs, file-editing tools, build first, test before "no", the three-part closing.
- [ ] Query commands do not load the engine; the p95 of `hello` and `explain` is measured.
- [ ] The advisor is a windowless console executable installed next to the application, not on PATH.
- [ ] The skill comes from `templates/`, with `name`, `description`, `license` and `metadata.version`, and no permission fields.
- [ ] The skill is in the right folders for each agent, checked against their current docs.
- [ ] Optional: the in-app installer, with backups, version hashes and tests on fake folders.
- [ ] The confidentiality test passes.
- [ ] The evaluation ran in an isolated environment and its metrics are reported.
- [ ] The application is listed in ADOPTERS.md.
