# C5S-AP · Council of advisors (draft 0.1)

> *Versión en español: [council-of-advisors.es.md](council-of-advisors.es.md)*

**Author:** Wilfredo Barrios · Coding5s, Guatemala. **License:** CC BY 4.0.

> **Status:** experimental draft, December 11, 2026. **It is not part of C5S-AP 1.0** and nothing in it is mandatory. It is a general definition, valid for any software; each application that tries it defines its own specialists. It is published to gather comments (in the repository's *issues*) and to record the idea.
>
> It assumes the [C5S-AP 1.0](../spec/c5s-ap-1.0.md) specification is known: its names (user, interpreter, advisor, interface, runner), its envelope, its commands and its codes.

## 1. The idea

In 1.0, each piece of software has **a single advisor**, which is the single source of truth. In the Council, that knowledge is split among **several specialist advisors**, each with a small set of tasks, and a **lead advisor** that receives the interpreter, directs it and approves the final product.

```mermaid
sequenceDiagram
  participant U as User
  participant I as Interpreter
  participant P as Lead
  participant X as Specialist X
  participant Y as Specialist Y
  I->>P: 1. who do I talk to?
  P-->>I: to specialist X
  I->>X: 2. specific questions, directly
  X-->>I: its section of the recipe
  I->>P: 3. I need something X does not have
  P-->>I: to specialist Y
  I->>Y: specific questions, directly
  Y-->>I: its section of the recipe
  I->>P: 4. complete recipe
  P->>X: evaluate your section
  P->>Y: evaluate your section
  Note over P,Y: validates everything, puts X and Y to work together, builds and approves
  P-->>I: product + report
  I->>U: the report, translated
```

**Mechanism: C5S-AP itself.** Each specialist is a normal 1.0 advisor (same envelope, same commands, same codes). The interpreter talks to them like to any advisor, and the lead talks to them the same way, as one more client. No communication protocol is invented. If calling the binary every time turned out to be slow, JSON-RPC 2.0 over stdio with the process kept open is used (the basis of MCP).

## 2. Who takes part

| Party | Does | Never |
|---|---|---|
| **Lead advisor** | Receives the interpreter; holds the **directory** of specialists; directs the interpreter; defines the **Storehouse** keys; knows the **shape** of each section; at the end validates, builds, approves and reports | Relays the conversations with the specialists; carries the specialists' knowledge |
| **Specialist** | Answers what belongs to its area; teaches the shape of its section; **evaluates the content** of its section with its own rules | Directs the interpreter to another specialist; writes to the Storehouse; talks to other specialists |
| **Interpreter** | Asks the lead for directions; talks with each specialist; writes the recipe; carries the user's decisions to the Storehouse; translates the report | Joins pieces on its own without the lead's approval |

**An advisor is a logical unit, not a file.** Each specialist can be its own executable, or a role inside an executable shared with the lead. For the interpreter it is the same: the skill only knows the lead, and when the lead directs it to a specialist, its `next` says **how to call it**:

```json
"next": {"advisor": "specialist_a", "invoke": ["<app>-a.exe"], "command": "explain", "topic": "..."}
```

or, if they share an executable, `"invoke": ["<app>.exe", "--advisor", "specialist_a"]`. Each specialist answers with the same envelope in both cases.

**Only the lead directs.** There are no intermediate leaders. If a specialist receives something outside its area, it answers "not mine" and its `next` points to the lead.

**Size for a first test:** few specialists (up to 5), to measure before growing.

## 3. The Council recipe

A single file, which the interpreter fills in step by step. **Each section has an owner:** the specialist whose rules govern it. The interpreter writes it guided by that specialist; the specialist does not write files.

```yaml
council_recipe: "0.1"
goal: "<what the user wants to achieve>"
storehouse:
  user_lang:  {value: es,  from: user}
  <key_a>:    {value: ..., from: user, asked_by: specialist_a}
  seed:       {value: 20261211, from: lead}
sections:
  specialist_a: {advisor: <app>-a, version: 0.1.0, ...}
  specialist_b: {advisor: <app>-b, version: 0.1.0, input_from: specialist_a.result, ...}
```

- Each section records the **version** of its specialist, so that the same recipe gives the same product.
- A section can **reference** another (`input_from: specialist_a.result`). The lead checks that the reference exists and fits.

## 4. The Storehouse

The resources the specialists share, so that **nobody asks the user the same thing twice**. Since advisors have no memory, **the Storehouse travels inside the recipe.**

- **Keys:** the lead defines them (`explain storehouse`), so that everyone calls the same thing by the same name. The user's language and the seed are always there; the rest depend on each application.
- **Each entry** records where it came from (`user` or `lead`) and who asked for it first.
- **How it is used:** the interpreter always sends the complete recipe. The specialist **reads the Storehouse by itself**: if the key is there, it uses it; if it is missing, it answers `ask_user` with that key and its real options. The interpreter asks once and writes the answer to the Storehouse.
- **Who writes:** only the user's decisions (through the interpreter) and the lead's common values. Specialists do not write to it.

## 5. The directory and the shape

- Each specialist declares in its `hello` a **directory card**: its area, keywords and the **shape of its section** (which fields it has, of which type, what it can reference).
- The lead keeps only that. With the directory it directs (the lead's `search` returns in `next` which specialist to go to). With the shapes it validates the **structure** of each section. It does not know what each specialist knows, but it does know what everything each one governs should look like.

## 6. Validation, at three levels

| Level | Who | What it checks | When |
|---|---|---|---|
| **Structure** | Lead | That each section has the declared shape | Whenever asked, and before building |
| **Content** | Each specialist | That what is inside the structure is correct under the rules of its area, even if the shape is valid | While the interpreter writes its section, and again before building, at the lead's request |
| **Whole** | Lead, with the specialists involved | That the sections fit together (what one section uses from another is what that other one produces) | Before building |

A correct structure does not guarantee correct content: that is why content is always evaluated by its specialist.

## 7. Build and approve

1. The interpreter hands the complete recipe to the lead (`validate`, then `build`).
2. The lead validates the structure and the whole, and asks each specialist involved to evaluate its section.
3. If everything passes, the lead puts the specialists to work together, builds the product in a temporary folder and **only once it is approved** moves it into place.
4. It delivers the product and **a single report** to the interpreter, which translates it for the user.

**Fixes:** the lead and the specialists fix **only technical issues** (a format, a broken reference, a value with an obvious fix). Anything that would change what the user asked for comes back as `ask_user`. **Every fix is written in the report.**

**If something fails:** the error says which section and which specialist (`path: sections/<name>/…`), with its `suggestion`, and no half-built product is left. The interpreter goes back to that specialist to fix it. Incompatible versions: exit code 3 of C5S-AP 1.0.

## 8. Guarantees

1. **One owner per piece of data:** each section has an owning specialist; the Storehouse is only written by the user and the lead.
2. **Only the lead directs.**
3. **Specialists do not talk to each other:** if one needs something from another, it is solved with references between sections, which the lead validates.
4. **No cycles** between sections.
5. **Validate before building;** nothing is left half-built.
6. **One question, once:** what is shared lives in the Storehouse.
7. **Determinism:** the same recipe, with the same versions and the same seed, gives the same product.
8. **Confidentiality:** each advisor reveals only what belongs to its area (confidentiality section of C5S-AP 1.0). The lead reveals the directory and the shapes of the sections, never the inside of the specialists.

## 9. Conformance (provisional)

Level **`full+council`**: the lead meets the Full level and each specialist meets at least Core, with `validate` for its section. The contract test checks the eight guarantees, that a specialist stops incorrect content even when the structure is right, and that the report records every fix.

## 10. What a proof of concept must measure

| Measure | Question |
|---|---|
| Interpreter's memory | How much does it spend visiting each specialist? Does it get lost with 5? |
| Calls | How many round trips does it make with the lead and with the specialists? |
| Errors caught | Do the specialists stop errors that a structure-only validation would let through? |
| Questions to the user | Does the Storehouse really prevent repeated questions? |
| Size and startup | How large are the binaries and how long do they take to start, sharing a folder and libraries? |
| Maintenance | Can one specialist be updated without touching the others? |

**Success criterion:** the Council clearly wins on at least one of these points without losing much on the others, compared with the same function done by a single advisor.

## 11. Open questions

- The exact shape of the directory card and of each section's shape.
- Whether third-party specialists will be allowed in the future.
- The final name of the extension (provisional: Council / *Consejo*).
