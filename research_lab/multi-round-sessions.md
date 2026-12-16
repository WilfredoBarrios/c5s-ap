# Multi-round creation sessions

> *Versión en español: [multi-round-sessions.es.md](multi-round-sessions.es.md)*

> **Lab.** This is a design proposal for C5S-AP and **it is not part of the specification yet**. The first implementations will be in Ixim Studio (single advisor) and in K'awex (Council of advisors). Once it is proven in the field, it will be proposed for version 1.1.
>
> **Version 2.** It incorporates the independent audit by four AI models: keeping the recipe and the product in sync, recovering from interruptions, safe replacement, opening the product safely, and the word "finish".

## 1. The idea

Today a C5S-AP session runs **in one go**: the user asks, the agent builds the recipe with the advisor, builds the file and delivers it. If the user wants changes, they start another session from scratch.

A **multi-round session** lets the user work on the same digital product over several passes:
1. the agent builds a first version;
2. it opens it in the main software so the user can look at it;
3. the user asks for changes in a clear message;
4. the agent applies those changes **to the same recipe** and builds again.

And so on, until the user finalizes the session.

It does not depend on any application: it works for a K'awex notebook, an Ixim blueprint or any product that a C5S-AP advisor builds.

## 2. The scope, small on purpose

- **Creation sessions only:** the agent uses the skill to create a new product in the main software.
- **The recipe is the single source of truth.** Each round changes the recipe and builds the product again from it.
- **There is no translation from product to recipe.** The advisor never reads a `.kawex` or an `.iximx` to rebuild its recipe.
- **Changes made by hand are not tracked.** The user is asked not to edit the product between rounds. If they do, a single fingerprint comparison detects it (section 6), and nothing is merged.

Out of scope for now:
- editing a product that existed before the session;
- reopening a finalized session;
- two sessions on the same product at the same time.

An **interrupted** session (the agent closed or lost its context) can be resumed (section 7), because it is still open.

## 3. The two modes

When a creation session starts, the agent offers two modes. It is a single question, with two real options:

| Mode | How it works |
|---|---|
| **Single round** | As today: it is built and delivered. The session ends there. |
| **Multiple rounds** | It is built, opened in the software, and the agent stops to wait for changes or for the session to be closed. |

- If the user does not choose, the agent uses **single round**.
- If the user already said it in their request (for example, "let's go step by step"), the agent does not ask.
- The multiple-rounds mode is only offered if the advisor declares `capabilities.rounds: true` (section 10).

## 4. The session file

In the multiple-rounds mode, the recipe stops being a temporary file of the agent. **It is saved next to the product**, with a fixed name that includes the product's extension, so that two products with the same name do not share a file:

```
<product name>.<extension>.c5s-recipe.json
```

For example, `ecuaciones_3d.kawex` goes with `ecuaciones_3d.kawex.c5s-recipe.json`.

The file has **two parts with different responsibilities**:
- **`recipe`:** what to build. It is the source of truth, and only the advisor says whether it is valid.
- **`session`:** what happened, in what order, and what the last confirmed result was.

```json
{
  "c5s_recipe": "0.1",
  "app": {"name": "kawex-lead", "version": "2027.1.0", "mode": "council"},
  "session": {
    "id": "s-7f3c…",
    "created_at": "…", "updated_at": "…",
    "status": "open",
    "round": 3,
    "pending": null
  },
  "product": {"path": "ecuaciones_3d.kawex", "sha256": "a2e3…"},
  "recipe_sha256": "5d10…",
  "recipe": { "...": "the complete recipe, with its seals if it is a Council" },
  "rounds": [
    {"round": 2, "request": "add an example with a spring", "changes": ["+ section 3", "+ 2 cells"], "recipe_sha256": "c81e…", "product_sha256": "9b40…"},
    {"round": 3, "request": "slider c from 0 to 1", "changes": ["calc: cell c"], "recipe_sha256": "5d10…", "product_sha256": "a2e3…"}
  ],
  "earlier_rounds": "Round 1: notebook with 5 sections on 3D parametric equations."
}
```

**States of `session.status`:**

| State | Meaning |
|---|---|
| `open` | The last round was confirmed and the session is waiting for changes. |
| `building` | A round is in progress, described in `session.pending` (section 5). |
| `finalized` | The user closed the session. There are no more rounds. |

**Rules:**
1. **The agent writes it.** The advisor never writes outside `--out`.
   - The agent always writes to a temporary file in the same folder, checks that it can be read and that it follows the schema, and then replaces the file.
   - If something fails, the previous file stays intact.
2. **The fingerprints come from the advisor, not from the agent.**
   - `build` returns in its response `data.sha256` and `data.bytes` of the file it wrote, and the agent copies them as they are to `product.sha256`.
   - If the advisor can compute it, it also returns the recipe's fingerprint (`data.recipe_sha256`). Each fingerprint has its own name and refers to one thing only.
3. **`product.path` is relative** to the folder of the session file. Normally it is just the file name.
4. **Versioned format.**
   - `c5s_recipe` has a JSON schema published in the repository.
   - The agent validates the file's structure; the advisor validates the recipe with `validate`.
   - A correct structure is never taken as a valid recipe without going through `validate`.
   - An unknown version is rejected.
5. **The history is short.**
   - `rounds` keeps **the last 5 rounds**, and the earlier ones are summarized in one line in `earlier_rounds`.
   - `changes` is produced by the advisor when it can (section 5). Otherwise, the agent writes it.
6. **Privacy.**
   - Requests are saved **summarized**, without copying the conversation.
   - The file may contain what the user wrote, and it stays in their folder: keeping it or deleting it is their decision.
   - The user is told about this the first time the file is created.

## 5. How a multiple-rounds session goes

**Start**
- Before creating a product, the agent looks in the working folder for `*.c5s-recipe.json` files with status `open` or `building`.
- If it finds one, it offers to **resume** it (section 7) or to **finalize** it before starting something new.

**Round 1**
1. The user asks for the product. The agent chooses the mode (section 3).
2. It works with the advisor as always: `explain`, `can`, `try`, `validate`.
3. It runs `build` **without `--replace`**. If a file with that name already exists (exit code 7), it asks the user for another name: it never overwrites in round 1.
4. It writes the session file with `status: open` and the fingerprint that `build` returned.
5. It opens the product (section 8) and makes the stop (section 9).

**Next rounds**
1. The user closes the software and writes their changes.
2. **If the request allows very different interpretations** (for example, "improve the chart"), the agent asks before touching the recipe, with concrete options.
3. The agent reads the session file and checks that the product exists and has the confirmed fingerprint (sections 6 and 7).
4. It applies the changes **to the existing recipe**, without redoing it.
   - If the advisor supports it, `validate --previous <previous recipe>` returns in `data.changes` which parts changed. That way, the summary of the round is written by the advisor, not by the agent.
   - If the agent says "I changed one cell" and the advisor says "five sections changed", the session viewer makes it visible.
5. **In a Council:**
   - the lead validates again the `stale` parts **and every part that depends on them**;
   - `build` is rejected while a single part is `stale` or invalid (as the Council 0.2.1 already requires).
6. **Before building, it marks the round as pending:** `status: building` and `pending` with the round number, the new recipe and its fingerprint. The last confirmed round is still saved.
7. It runs `build --replace --expect <confirmed fingerprint>` (section 6).
8. **If `build` succeeds,** it confirms the round in a single atomic replacement:
   - the new recipe;
   - `product.sha256` with the fingerprint that `build` returned;
   - the round added to `rounds`;
   - `pending: null`;
   - `status: open`.
9. It opens the product and makes the stop.

**If something fails in the middle of a round**
- If `validate` fails, the agent fixes the recipe in memory. The session file does not change.
- If it fails twice in a row for the same reason, it goes back to the last confirmed recipe and asks the user for clarification.
- If `build` fails, the previous product stays intact (section 6), the round is not recorded, `pending` is cleared and the agent explains what happened.

## 6. Replacing without losing work

Each round replaces the product with `build --replace --expect <sha256>`. To declare `rounds: true`, the advisor must:

1. **Check the fingerprint inside the advisor itself**, right before writing, with the file open in exclusive mode while it compares and replaces, so nobody changes it in between.
2. **Write a temporary file in the same folder first** and replace the original atomically. If the replacement fails, the original stays intact and the temporary file is deleted.
3. **Retry a few times** (for example, 3 times every 150 ms) if the file is locked for a moment: a OneDrive sync, an antivirus.

**Possible answers:**

| Situation | Exit | What the agent does |
|---|---|---|
| The file exists and the fingerprint matches | 0, with a new `data.sha256` | Confirms the round |
| The file exists and the fingerprint does **not** match | 7 · `C5S-RND-001` | Offers two options (below) |
| The file **does not exist** (deleted, moved, renamed) | 7 · `C5S-RND-002` | Asks where it is, or recreates it (below) |
| The file is still **locked** after the retries | 6 | Asks to close the software and retries |
| The temporary file cannot be written | 6 | Explains the problem with the environment |

The 1.0 guarantee ("if `validate` passes, `build` works") covers the recipe, not what happens to the files on disk. File conflicts are answered with exit codes 7 and 6.

**On `C5S-RND-001`** (the file changed outside the session), the agent shows the path and the date of the current file and offers:
1. **Continue from the recipe.**
   - First, **the agent** copies the current file to `<name>.manual-<YYYYMMDD-HHMMSS>.<extension>`.
   - Then it retries with the current fingerprint.
   - The closing of the session mentions where that copy is.
2. **Stop here.** The session is finalized and the file stays as the user left it.

**On `C5S-RND-002`** (the file is not there), the agent asks: "I can't find the file. Did you move it or rename it?":
- **If the user gives the new path,** the agent checks the fingerprint and, if it matches, updates `product.path` and continues.
- **If not,** it offers to recreate it from the recipe, with `build` without `--replace`, or to finalize.

## 7. Resuming an interrupted session

The agent may close or lose its context in the middle of a session. Everything needed to continue is in the session file, so **the agent does not depend on the chat history**: it does not invent anything that is not there.

**Checks, in order:**
1. **The session file** exists, can be read, follows the schema and its version is known. If not, the agent does not build: it offers to finalize (the product stays as it is) or to start a new session, warning that the previous recipe is lost.
2. **The session** is not finalized.
3. **The product** exists. If not, the `C5S-RND-002` path is followed (section 6).
4. **The product's fingerprint** is compared according to the state:

| State | Product fingerprint | What it means | What the agent does |
|---|---|---|---|
| `open` | equal to the confirmed one | Everything is in order | Continues with the next round |
| `open` | different | Changed by hand | The `C5S-RND-001` path |
| `building` | equal to the confirmed one | The pending round was never built | Clears `pending` and repeats it |
| `building` | different | Either the pending round was built and not confirmed, or there was a change by hand | The check below |

**The round that was built but not confirmed.** This is the most delicate case: the agent closed right after a successful `build`, before updating the session file. It is not a change by hand, it is a half-finished round, and it can be told apart without the advisor remembering anything:
- The agent builds the pending recipe in a temporary folder (`build --out <temporary>`) and compares its fingerprint with the product's.
- **If they match,** the pending round was built: the agent confirms it.
- **If they do not match,** it is treated as a change by hand (`C5S-RND-001`).

For this, `build` must be **deterministic**: the same recipe produces the same bytes. It is another requirement to declare `rounds: true` (section 10). Ixim Studio and K'awex already meet it.

A session that the user abandons (stops answering, closes everything) **stays `open`**: silence is never read as "finish". The next time they work in that folder, the agent offers to resume it or to finalize it.

## 8. Opening the product in the main software

The advisor does not open windows (a 1.0 rule). The one who opens the product is **the agent**, with a command that the advisor declares to it.

In `hello`, the advisor says how a product is opened **on the computer where it is installed**. Since the advisor is local, it knows its operating system, and a list per platform is not needed:

```json
"open": {"command": ["C:\\Program Files\\K'awex\\K'awex.exe", "{path}"], "label": "K'awex"}
```

**Rules for the agent:**
1. `command` must be a non-empty list of strings with **exactly one** `"{path}"` element. If it is not, the agent does not use it.
2. `{path}` is replaced by the **absolute path** of the product, as **a single argument**. It is never concatenated into a string.
3. It runs **without a command interpreter** (no `cmd /c`, no `sh -c`).
4. It runs **detached**: the agent launches the program and moves on, without waiting for it to close. If it waited, its terminal would stay blocked while the software is open, and the user could not write to it.
5. If there is no `open`, or the agent cannot run programs, or the command fails, it tells the user how to open it, with the names from `user_terms` (for example, "File → Open…") and the product's path.
6. **The stop message says what really happened:** "I opened…" only if it was opened, and otherwise "Open it from…".

## 9. The stop and the closing

**The stop message,** always with the same structure, in the user's language and with the real names of the interface:

> **Round 2 ready.** I opened *Parametric equations in 3D* in K'awex so you can review it.
>
> This round added a section with a spring and two new cells.
>
> - **Look at it, but do not change it by hand:** the next round is built from the recipe, and changes made by hand would be lost.
> - **Do you want changes?** Close K'awex and write to me what to change, in as much detail as possible. For example: "in section 2, make the slider go from 0 to 1". If your request can be understood in several ways, I will ask before changing anything.
> - **Do you like how it turned out?** Write **finish** and I will close the session.

**How the closing is recognized:**

| The user writes | The agent |
|---|---|
| Only the closing word (`finalizar`, `finalizar sesión`, `finish`, `finalizar.`) | Finalizes the session |
| A short message that sounds like closing ("done", "that's it", "it's fine like this") | Asks: "Shall I finalize the session?" |
| The word inside a request ("finish section 2 with a summary") | Treats it as a normal request |

The list of words per language lives in the skill, not in the protocol.

**When finalizing:**
- nothing else is built;
- `status` becomes `finalized`;
- the agent delivers the usual closing: what was done, what is left to finish in the software (with its paths) and, if there is one, where the backup copy of a change by hand is;
- the session viewer stops monitoring.

**The round limit** is a policy of the skill, not of the protocol:
- from **round 8** on, or earlier if the agent's context is getting close to its limit, the agent suggests finalizing;
- it does not block it.

The reason is not only the size of the context: after many rounds, the agent's partial changes tend to drift. And since the product is a **starting point**, the natural thing after finalizing is to finish it in the software.

## 10. What changes in the protocol (proposal for 1.1)

| Piece | Change |
|---|---|
| `hello` | Declares `capabilities.rounds: true` and, optionally, `data.open` (section 8). |
| `build` | Accepts `--replace --expect <sha256>` (section 6). Always returns `data.sha256` and `data.bytes` of the written file. |
| `validate` | Optional: `--previous <recipe>` returns `data.changes`. |
| Codes | `C5S-RND-001` (the fingerprint does not match) and `C5S-RND-002` (the file does not exist), both with exit code 7. |
| Session file | Format `c5s_recipe` 0.1 (section 4), with its JSON schema and an example in the repository. |
| Skills (guide) | The mode question, the start, the cycle of rounds, the stop, the closing and the recovery. |
| Session viewer | A session can have several rounds; each round is a block, and monitoring ends when the session is finalized. |
| Synthetic sessions | A multi-round session generates examples of **changes to an existing piece of work**, which are worth more for training than one-go sessions. |

**Requirements to declare `rounds: true`:**
1. `--replace --expect` with the check and the replacement of section 6: exclusive mode, a temporary file in the same folder, atomic replacement, the original intact if something fails, and short retries.
2. The codes `C5S-RND-001` and `C5S-RND-002`.
3. `data.sha256` in every successful `build`.
4. **Deterministic `build`:** the same recipe produces the same bytes.

None of this changes 1.0: an advisor that does not declare `rounds` works exactly the same, and the agent uses a single round.

## 11. Open questions

1. **Reopening a finalized session** to keep working on the same product. Today it is out of scope. The session file already has what is needed, but it would have to be decided how to check that the product has not changed since the closing.
2. **Should `data.changes` have a common format,** or does each advisor describe its changes as it likes?
3. **Should the main software reload the product by itself if it is still open,** instead of asking to close it? It would be an improvement of each application, not of the protocol, and not for 1.1: first it must be solved what happens with unsaved changes and with a file that is replaced while the application is reading it.
4. **How does it behave with two agents** on the same folder at the same time? Today it is out of scope. The exclusive mode of section 6 keeps them from overwriting each other, but it does not coordinate them.

## 12. Field test

**A · Functional**
1. **K'awex,** the notebook on 3D parametric equations:
   - create;
   - add an example;
   - change the range of a slider;
   - finalize.
2. **Ixim,** a blueprint:
   - create;
   - add a related table;
   - change a distribution;
   - finalize.
3. **Six rounds in a row,** to check that `rounds` never goes over 5 entries and that in round 8 the suggestion to finalize appears.

**B · Integrity**

| Action between rounds | Expected result |
|---|---|
| Change the product by hand | `C5S-RND-001`, the backup copy and nothing lost |
| Delete or rename the product | `C5S-RND-002`; with the new path, it continues |
| Delete or corrupt the session file | It does not build; it offers to finalize or start again |
| Two products with the same name and a different extension | Each one with its own session file |
| Leave the software open | Retries and then exit code 6, with the original intact |
| Ask with "finish section 2…" | It is applied as a change; the session does not close |
| Write "done" | The agent asks before closing |

**C · Interruptions**

| The agent closes… | Expected result |
|---|---|
| …after `validate` | The product does not change |
| …during `build` | The previous product stays whole |
| **…after `build` and before confirming** | **The pending round is recognized and confirmed, without treating it as a change by hand** |
| …after confirming, before opening | The round stays confirmed |
| …and a new conversation is opened | It offers to resume and does not invent anything that is not in the session file |

**D · Council**
- Change a part that two others depend on: all three are validated again.
- Try to build with a `stale` part: `build` rejects it.

**In each round, measure:**
- tokens;
- time;
- how many parts were validated again;
- whether the agent modified the recipe or rewrote it (comparing with `data.changes`).
