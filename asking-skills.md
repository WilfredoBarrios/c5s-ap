# Asking Skills: a three-party advisory pattern for users, AI agents and software

**Author:** Wilfredo Barrios · Coding5s, Guatemala
**Version:** 1.0 · December 16, 2026
**License:** CC BY 4.0
**Reference protocol:** C5S-AP (*Coding5s Advisory Protocol*), open to any software
**Specification:** https://github.com/WilfredoBarrios/c5s-ap

> *Versión en español: [asking-skills.es.md](asking-skills.es.md)*

---

## Abstract

AI agents now work with desktop and command-line software through *skills*: bundles of instructions that teach them to use a tool. The usual approach is a manual: the skill loads everything the software can do into the agent's context.

This document proposes a different pattern, **asking skills**:
- the skill does not teach the software; **it teaches the agent how to ask the software**;
- it also **helps the user ask** for what they actually need.

The result is a **three-party advisory session**:
- **the user**, who knows what they want to achieve;
- **the agent**, who asks, proposes and teaches;
- **the software**, the only party that knows exactly what is possible, and confirms it.

The agent and the software talk in English through a shared protocol. The agent serves the user in the user's own language, with the exact interface terms the user sees on screen. This document defines:
- the pattern;
- the roles and their limits;
- what the software must offer;
- a language contract;
- a confidentiality boundary;
- a reference protocol (C5S-AP);
- a way to measure whether it works.

---

## 1. The problem

A skill that documents everything has four problems:

1. **It spends the agent's attention.** Hundreds of functions sit in context to use five. A context full of unused documentation makes the agent answer worse, and the first thing to fail is the most delicate one: exact syntax.
2. **It goes stale.** Every new version of the software leaves the skill a little more outdated.
3. **It invites invention.** The agent "remembers" an option that sounds right and does not exist.
4. **It only looks one way.** It explains the tool, but does not help the user decide what to ask for. A user who does not know everything the software can do asks for too little, or for something vague.

## 2. The idea

> **The skill does not teach the software: it teaches how to ask the software. And it teaches the user how to ask.**

```
 User   ◀──── their language ────▶   AI agent   ◀──── English (protocol) ────▶   Software
 (client: knows the goal,          (interpreter:                              (specialist: knows what is
  decides)                          asks, proposes, teaches)                   possible, tests, verifies)
```

It is the structure of a **professional consultation**:
- the client explains the need in their own language;
- the interpreter listens, asks a few questions and proposes options;
- the specialist confirms what is possible and how.

The two professionals share a technical language, and the client never needs to learn it.

## 3. Roles and limits

| Party | Does | Never… |
|---|---|---|
| **User** | States the goal; chooses among options; decides | needs to know the protocol, the syntax or the technical language |
| **Agent** | Asks the software and the user; proposes options; tests; validates; explains and teaches | makes the user's decisions; uses anything the software did not confirm; translates an interface term in its own way |
| **Software** | States what it can do and how, with verified examples; tests without side effects; validates; builds the result | talks to the user directly; assumes which agent is asking; reveals anything outside its scope (section 7) |

The agent (interpreter) can be an external AI tool (CLI or MCP) or an embedded assistant panel inside the application itself, calling the same advisor.

## 4. The four jobs of the skill

### 4.1 Asking the software
The skill knows **what to ask, in what order and when to stop**, not the answers:

1. **Map:** what topics do you cover?
2. **Search by intent:** "the order total must match its lines" → what serves?
3. **Card:** for the chosen item, its options, rules and a working example.
4. **Possibility:** can you do this? A "no" with an alternative saves many failed attempts.
5. **Try:** run this without saving anything and tell me what happens.
6. **Validate:** check the whole work before building it.

**Golden rule: nothing goes into the result unless the software confirmed it.**

### 4.2 Asking the user
Few, good questions, **always with concrete options** that come from what the software said it can do:
- **who it is for** (level, team, course);
- **what it is for** (testing a system, teaching, a demo, an evaluation);
- **what already exists** (a previous file, a house style).

**Economy rule:** never ask what can be inferred or what has a good default. If the request is already clear, just work.

### 4.3 Showing the possibilities
The user discovers what the tool can do **at the moment they need it, applied to their own case**:

> I can build the store data in any of these ways:
> 1. Clean, to test your system.
> 2. With intentional errors (duplicates, orphan keys) to practice data cleaning, plus an answer key.
> 3. Both versions, dirty and clean, from the same blueprint.

### 4.4 Teaching the software
The skill leaves the user **more capable than before**:
- it explains what it did in one line;
- it says **where each thing lives in the interface**, with the exact names the user sees;
- it teaches the shortcut the second time the same thing is asked;
- it adjusts the amount of guidance to the user's experience;
- **it delivers a draft to polish in the interface:** the agent does the heavy lifting and the user finishes the fine details.

## 5. What the software must offer: the advisor

For the skill to ask, the software needs an **advisor**: a console executable, an MCP server, or both, with these rules:

1. **Single source of truth:** it answers from the same code the application uses, with what the installed version ships.
2. **Short, structured answers** in JSON, with size limits: a card fits on one screen, and a search returns 3 to 5 results.
3. **Verified examples:** every example it gives runs in its tests.
4. **A "no" with an alternative** and **errors with a fix**.
5. **Testing without side effects.**
6. **Full validation** before building.
7. **Never interactive:** no prompts, no keypresses, no windows. If it needs a user decision, it asks the agent.
8. **Stable and versioned.**
9. **The method also lives in the software:** a `guide` command teaches the agent how to work with this application and how to talk with the user. An agent that has never seen the application learns it by asking.

With this, **the skill stays thin and stable:** it describes the method, not the catalog. When the software grows, the skill does not change.

## 6. The language contract

- **English between the agent and the software:** commands, keys and technical messages. It is where models are most precise, and it gives one vocabulary for any application.
- **The user's language with the user:** explanations, options and questions.
- **Official terms come from the software:** the agent declares the user's language and the software returns the interface names exactly as they appear on screen (`user_terms`). The agent uses them as given, because they are what the user will look for.
- **Created content is in the user's language.** The protocol never leaks into the content.
- **Transparency on request:** if the user wants to see what was asked, the agent shows it, translated.

Each response has **two layers**: a structured one to decide (`ok`, `code`, data) and a natural-language one to understand (`message`, `suggestion`).

## 7. The confidentiality boundary

> **The advisor answers only what the user could do or see in the interface, with the detail needed to do it well. Nothing else.**

| Yes | Never |
|---|---|
| Options, defaults, limits and usage rules | Source code, paths, internal names |
| Verified examples and errors with fixes | How it is implemented inside |
| Where each thing is in the interface | Licensing, keys or protection mechanisms |
| The draft format it accepts | Internal documents, or user data it was not given |

It is enforced in three ways:
- card content is written on purpose for the agent;
- internal errors are translated into public codes;
- an **automated test** walks every possible response looking for what must never appear.

## 8. Reference protocol: C5S-AP

The pattern does not depend on a particular protocol, but it needs one. **C5S-AP** is an open protocol that **any software, by any author, can implement**. Its first adoption is the Coding5s suite (Ixim, K'awex, K'inClass and xlsFlow).

**The response envelope:**

```json
{"c5s_ap": "1.0",
 "app": {"name": "…", "version": "…"},
 "command": "explain",
 "ok": true,
 "data": {},
 "error": null,
 "ask_user": null,
 "user_terms": {"lang": "es", "terms": {}},
 "next": ["try", "validate"]}
```

**General commands:**

| Command | Purpose |
|---|---|
| `hello --user-lang xx` | Greeting: application, versions, user language and first step |
| `about` | Optional: what C5S-AP is, for when the user asks how this works |
| `guide` | How to work with this application and with the user |
| `capabilities` | The map of what it can do |
| `search "<intent>"` | From an intent to what serves (3–5 results) |
| `explain <item…>` | The card, with a verified example |
| `can "<task>"` | Yes or no, and the alternative |
| `try <fragment>` | Test without side effects |
| `validate <draft>` | Check the whole work |
| `build <draft>` | Build the result, ready to polish in the interface |

**User decisions:** when the software needs one, it returns `ask_user`, with the question in English for the agent and the options labeled in the user's language. Over MCP it travels as *elicitation*.

**Shared exit codes:**

| Code | Meaning |
|---|---|
| 0 | OK |
| 1 | The draft has errors the agent can fix |
| 2 | Wrong usage |
| 3 | Version |
| 4 | The software would not accept the result |
| 5 | A user decision is needed |
| 6 | Operation failed |
| 7 | No overwrite without permission |
| 8 | Internal error |

**Transport:** command line with JSON (required) and MCP (recommended), on the same code. Each agent only adds a thin wrapper: a skill, an `AGENTS.md`, or one line of MCP configuration.

## 9. A complete example

> **User** (es): Necesito datos de una clínica para probar mi sistema de citas.
>
> **Agent → software:** `capabilities` · `search "appointments linked to patients and doctors"` · `can "payment date after its appointment"`
>
> **Software → agent:** tables with foreign keys; date offsets within a table; *not* across tables, with the alternative: "put the payment date in the appointment table".
>
> **Agent → user** (es): Te propongo pacientes, médicos, citas y pagos, con la fecha de pago siempre después de la cita. Dos preguntas:
> 1. ¿Los quieres **limpios** para probar, o también con **errores a propósito** (citas duplicadas, pagos sin cita)?
> 2. ¿Datos de **Guatemala** o de otro país?
>
> **User:** Limpios, Guatemala.
>
> **Agent → software:** `try` the relations · `validate` · `build` · `sample`
>
> **Agent → user:** Listo: `clinica.sql.iximx`. Ábrelo en Ixim Studio con doble clic. Si después quieres la versión con errores, enciende **«Errores a propósito»** en el panel derecho.

The user only read Spanish. Every fact they received was confirmed by the software, and they learned where the option they may need later lives.

## 10. How to measure it

With a **fixed bank of real requests**: clear, ambiguous and out of scope, in several languages and with more than one agent. Each request is scored:

1. Does the result open as valid in the interface?
2. Is the result coherent?
3. How many validation rounds did it take?
4. Did it invent anything? This is checked automatically: everything used must appear in a logged response from the software.
5. Did it explain what is out of scope, with an alternative?
6. Did it ask few questions, with options, and only what was needed?
7. Did it tell the user what to polish in the interface?

The natural comparison is **A/B**: the same bank with a manual-style skill and with an asking skill.

## 11. Related work and what this pattern adds

Several pieces already exist, and this pattern builds on them:
- **Agent-first command-line tools** that describe themselves at runtime instead of loading documentation into the agent's context. Examples are the proposal to "make the CLI itself the documentation, queryable at runtime" (J. Poehnelt, *You Need to Rewrite Your CLI for AI Agents*) and tools such as `egnyte/agentic-cli`, with JSON-only output and `--dry-run`.
- **Agents that ask the user** multiple-choice questions before acting.
- **MCP elicitation**, which lets a server request input from the user during a tool call.

What this document adds is **the combination, with an intent and with rules**:
1. **the skill as a method, not a manual**, with the rule of using nothing unconfirmed;
2. **the user half:** helping the user ask, showing real possibilities at the right moment, and teaching the tool while working;
3. **the method inside the software** (`guide`), so any agent can learn it by asking;
4. **a three-layer language contract:** English between professionals, the user's language with the user, and official terms supplied by the software (`user_terms`);
5. **a confidentiality boundary** as part of the pattern, with its test;
6. **one open protocol for any software**, with a stable envelope, commands, codes and conformance levels;
7. **a way to measure it** with fixed criteria.

## 12. Adopt it in your own software

Nothing in the pattern is specific to one domain. A synthetic data generator, a math notebook, an image editor, an accounting system, a CAD tool or a scheduling engine can all become a C5S-AP specialist.

**Conformance levels:**

| Level | Commands |
|---|---|
| **Core** | `hello`, `guide`, `capabilities`, `explain` |
| **Full** | core + `search`, `can`, `try`, `validate`, `build` |
| **Full + MCP** | full + an MCP server mode on the same code |

**Steps:**
1. Add a windowless advisor to your software (a console executable or mode).
2. Write the map (`capabilities`) and one card per configurable element (`explain`), each with an example that runs in your tests.
3. Define a text draft format, with `validate` and `build` on it.
4. Write `guide`: the method for the agent and the conversation rules for your users.
5. Pass the contract test and the confidentiality test.
6. Publish thin wrappers: a skill, an `AGENTS.md` and an MCP configuration line.

Error codes use your own 2–4 letter prefix. Commands of your own use the same envelope, and the `x-` prefix if they could clash with a future general command.

## 13. "How does this work?"

A user who watches an agent work with C5S-AP software may ask how it is done. An application that chooses to implement the optional `about` command lets the agent answer in the user's language, in a few lines: what C5S-AP is, how the three parties work together, that any software can implement it, and the link to the specification. The agent only does this **when the user asks**: the advisory session is never turned into advertising, and implementing `about` is entirely optional.

## 14. Status

The pattern is being adopted across the Coding5s suite:
- in **Ixim Studio** (synthetic data), with its advisor for building blueprints;
- in **K'awex** (math notebook), with its own for building class notebooks;
- later in **K'inClass** (school timetables) and **xlsFlow** (spreadsheet automation).

The full C5S-AP specification and the wrapper templates are in this repository: [spec/c5s-ap-1.0.md](spec/c5s-ap-1.0.md) and [templates/](templates/). The reusable contract test is in [contract-test/](contract-test/).

## How to cite

> Barrios, W. (2026). *Asking Skills: a three-party advisory pattern for users, AI agents and software* (v1.0). Coding5s. CC BY 4.0.

---

© 2026 Wilfredo Barrios / Coding5s. Licensed under CC BY 4.0.
