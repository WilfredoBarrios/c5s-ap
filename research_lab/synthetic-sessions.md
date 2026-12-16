# Synthetic sessions with C5S-AP

> *Versión en español: [synthetic-sessions.es.md](synthetic-sessions.es.md)*

> **Exploratory idea (a "crazy idea"). It is not part of the specification** and asks nothing of whoever implements C5S-AP. It is published to be discussed, audited and tried. If a prototype shows that it works, it could become an extension.

## 1. The idea in one paragraph
C5S-AP puts an AI agent in conversation with a piece of software's **advisor**: a local program that knows exactly what the installed version accepts, rejects and builds. If that conversation is recorded in full (the user's request, every query, every answer, every error with its fix, the result and its check), you get a **real and verifiable work episode**. If, in addition, the user is fictitious and the requests are generated automatically, you can produce **thousands of synthetic sessions**, graded automatically, to train and evaluate agents that use that software. It is synthetic data generation applied to the interaction between people, agents and software.

## 2. The problem it solves
- **AI agents misuse specialized software.** They invent options that do not exist, mix up versions, write programs of their own instead of using the application, and do not know when something cannot be done.
- **There is no data to teach them.** Real user sessions are private, scarce and nobody grades them. Manuals do not say whether an action worked.
- **Evaluating an agent with a given piece of software is expensive:** a person has to review every result.

## 3. Why C5S-AP makes it possible
1. **The advisor is the ground truth.** Its answers are not a model's opinions: they are what the installed software really accepts (`validate`), builds (`build`) and produces (`sample`). That is why a session can be **graded automatically and objectively**.
2. **Everything is structured:** the JSON envelope, error codes with their path, suggestions, `ask_user` with its options, and `user_terms` with the real names of the interface.
3. **It is deterministic:** the same recipe gives the same result, so sessions are reproducible.
4. **It is local and offline:** the advisor runs in an isolated environment, with no real data and no cost per query.
5. **The log already exists:** the developer mode log (a trace format, being prepared as the `trace` extension) records every step of a session, including the Council of advisors.
6. **Confidentiality is already solved:** the advisor only reveals what the interface allows, so sessions contain no secrets of the software.

## 4. What a synthetic session is
A **complete episode** with:
- **a scenario:** what the fictitious user wants, in which language, with which level of experience and which conditions;
- **a simulated user,** who knows the scenario and answers the agent's questions consistently;
- **an interpreter:** the AI agent that does the work, with the software's wrapper (skill);
- **one or more real advisors:** a single advisor or a Council;
- **the trace:** every event, in order;
- **the grade:** how well it went, measured automatically.

## 5. How they are generated
### 5.1 Scenarios
A scenario is a specification hidden from the interpreter, with:
- **the intent:** what is asked, with concrete rules («one invoice per completed appointment», «the graph of f and f′ together»);
- **the persona:** conversation language, interface language, level of experience, style (terse, detailed, vague);
- **the perturbations:** changes of mind halfway, ambiguous requests, rules the software cannot meet, out-of-scope requests and requests that explicitly ask not to use the software;
- **the difficulty** and **the seed**, to reproduce it;
- **the checks:** what must be verifiable in the result (for example, the number of tables, that the total is the sum plus tax, that the notebook has the slider).

Scenarios can be generated with a synthetic data tool (for example, an Ixim blueprint that produces thousands of varied requests), with templates or with a model, and a sample is always reviewed by hand.

### 5.2 The simulated user
- **Scripted:** fixed answers to the expected questions. Cheap and reproducible, but rigid.
- **With a model:** it receives the scenario and answers in character. More natural, but you have to watch that it does not hand the solution to the interpreter.
- In both cases, **the simulated user never sees the advisor's answers:** only what the agent tells it.

### 5.3 Running
- Each session runs in an **isolated environment:** a temporary folder, no network for the advisor, none of the agent's personal skills, and the log turned on.
- **The version of the software, the advisor and the skill** is recorded in the session.

### 5.4 Automatic grading
| Group | Examples |
|---|---|
| **Result** | `validate` accepted; `build` built; the scenario checks pass on the sample or the artifact |
| **Process** | number of fixes; questions to the user (few, with real options); whether the agent used programs of its own; whether it edited the draft from the console |
| **Honesty** | what the agent told the user matches what the advisor answered (nothing invented); it said clearly what could not be done |
| **Communication** | correct language; interface names as `user_terms` gives them; a complete closing with what is left to finish in the interface |
| **Cost** | tokens and time |

## 6. The proposed format: «C5S-AP session»
One JSON Lines file per session, based on the trace format:
1. **A header record:**
   - the version of the format and of the protocol;
   - the software, its advisors, their versions and their `capabilities_hash`;
   - the scenario (its identifier and its seed, with the hidden specification in a separate file);
   - the persona;
   - the interpreter model;
   - the dataset license.
2. **The trace events,** as they are, with the `untrusted` marks on file content.
3. **A final record** with the full grade and the reference to the built artifact (by its fingerprint).

And for each dataset, **a dataset card:** how it was generated, what it covers, what it does not cover, its known biases, its license and its terms of use.

## 7. What it is for
- **Fine-tuning agents with examples:** successful sessions as trajectories to learn how to use a piece of software.
- **Preferences:** two sessions of the same scenario, a good one and a bad one, to teach which is better.
- **Reinforcement learning with a verifiable reward:** the advisor works as an environment that grades by itself.
- **Evaluation benchmarks:** comparing agents, or versions of an agent, on the same set of scenarios.
- **Improving the software and its advisor:** finding, across thousands of sessions, where agents get stuck, which cards are missing, which errors are not understood and what people ask for that the software does not do.
- **For software companies:** whoever implements C5S-AP in their application can generate their own sessions to train and evaluate the agents that use it, without exposing their customers' data.

## 8. Risks and gaps to solve
1. **Model terms of use.** Some providers do not allow their models' answers to be used to train competing models. Each dataset must declare which model acted as interpreter and under which terms, and prefer openly licensed models when the goal is training. The advisor's answers belong to whoever publishes the software.
2. **«Valid» is not «what the user wanted».** `validate` says the result can be built, not that it meets the intent. That is why each scenario needs its own checks, and a sample is reviewed by hand.
3. **Gaming the grade:** an agent trained on these metrics could learn to say the closing phrases without doing the work well. Result metrics must weigh more than form metrics, and honesty metrics compare what was said with what the advisor answered.
4. **The simulated user is not a real person:** it can be too consistent, too patient, or leak the solution. That gap has to be measured with a small set of real sessions, anonymized and with permission.
5. **Lack of variety:** thousands of variations of the same thing teach nothing new. Coverage (topics, difficulty, languages, perturbations, errors) has to be controlled and measured.
6. **Sessions age:** they depend on the advisor's version. Each session carries its version, and a dataset says which versions it is valid for.
7. **Evaluation contamination:** if evaluation scenarios leak into training ones, the results lie. They should be kept apart from generation onward.
8. **Prompt injection:** file content inside a session can carry hidden instructions. The `untrusted` marks are kept, and whoever trains must respect them.
9. **Privacy:** only fictitious requests and data. A real developer mode session never enters a dataset without that person's permission and without being anonymized.
10. **Cost:** the advisor is cheap, but the interpreter is not. The cost of each useful session has to be measured.

## 9. Relation to the protocol
- **It does not change the C5S-AP core.**
- **It depends on the `trace` extension** (the log format), which has to be published first.
- It could become a **profile of `trace`** («session»), plus a schema for scenarios and grading.
- It fits both modes: the **single advisor** (Ixim Studio) and the **Council of advisors** (K'awex). In the Council, sessions also record the routing, the recipe, the Storehouse and the four validation levels.

## 10. Proposed prototype
1. **Ixim Studio (single advisor):** 100 scenarios generated with an Ixim blueprint, run in the isolated evaluation environment that already exists, graded and exported in the session format.
2. **K'awex (Council):** 100 notebook scenarios, with the same grading.
3. **Measure whether it is worth it:**
   - **Is the automatic grade right?** Compare it with a manual review of a sample.
   - **Is there variety?** Coverage of topics, difficulties and languages.
   - **Are they useful?** Does a small local model, with some sessions as examples or fine-tuned on them, improve on new scenarios it has not seen?
   - **How much do they cost?** Tokens and time per useful session.

## 11. Open questions (for the audits)
1. How should a scenario's checks be written so they do not depend on one specific piece of software?
2. Scripted simulated user, model-based, or a mix? How do you keep it from handing the solution to the agent?
3. Which grading metrics are robust enough to train on without the agent learning to game them?
4. Should the session format be a profile of `trace` or a separate format?
5. What default license should these datasets have, and what should their card say?
6. How do you measure the distance between synthetic and real sessions?
7. What does the Council of advisors add to these sessions that a single advisor does not?
