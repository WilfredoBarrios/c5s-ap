# Session viewer: seeing what happens in a C5S-AP session

> *Versión en español: [session-viewer.es.md](session-viewer.es.md)*

> **Lab.** This already works in two Coding5s applications (Ixim Studio and K'awex), but **it is not part of the specification**. Here we tell what we built, what we learned and what is missing, so it can be discussed and, once proven in the field, proposed as an optional extension (`trace`).

## 1. The idea

A C5S-AP session has three parts: the user, the AI agent (the interpreter) and the application's advisor. Usually you only see what the agent tells you. The viewer is a separate window that shows **everything that happens, live**:
- the user's messages;
- every command the agent sends to the advisor, and every answer;
- every error and its fix;
- in a Council, every request from the lead advisor to a specialist.

It works like the clear plastic case over an engine: it changes nothing, it only lets you see how it works. It is meant for whoever develops or evaluates an integration and does not want to rely only on what the agent says it did.

**What it is not:**
- it is not telemetry: nothing leaves the computer;
- it is not mandatory: it is an optional tool and it does not change any protocol answer;
- it does not monitor just anything: only the sessions that use the application and its skill. If the session does not use them, monitoring stops.

## 2. How it is built

The advisor does not see the conversation between the user and the agent. That is why two sources write to the same log:

1. **The agent's hooks.** Coding agents can run a command at certain moments: when a user message arrives, before and after a tool is used, and at the end. Those hooks record:
   - the user's and the agent's messages;
   - the calls to the advisor with their answers, including the ones that fail;
   - the tokens spent.
2. **The session log:** one JSON Lines file per session, one line per event. Each line says who talks to whom (`user → interpreter`, `interpreter → advisor`, `advisor → interpreter`, `lead → specialist`), the command, the answer envelope, the exit code and the time.

The **viewer** is an application window that reads that file while it is being written.

Rules we set for ourselves:
- Monitoring **never** changes an answer or an exit code.
- If the log cannot be written, the session goes on as usual. Not even a warning appears in `diagnostics`.
- The log is local, and the user can ask for their messages not to be kept.
- A hook must be very fast. Some agents wait for it to finish before going on; in our tests a hook takes less than 100 ms.

## 3. What the window shows

- **A strip with the participants:** the user, the agent (and its model, if the agent reports it), the advisor and, in a Council, each specialist with its version.
- **A timeline** with one row per event. Each row says from whom and to whom («Interpreter → Advisor», «Advisor → Interpreter», «Lead → Specialist»). Fixes are marked, and the viewer warns when the agent uses a program of its own instead of the advisor.
- **The detail of each row:** when you select it, you see the full JSON of the command and the answer, collapsible and with a button to copy it.
- **Counters:** calls to the advisor, errors, fixes, time and tokens.
- **At the end:** the viewer stops monitoring when the work is done, offers to save the session and has a «Keep monitoring» button.

## 4. What we learned with three agents

We tried it with Claude Code, Codex and Antigravity. Each one configures hooks its own way and has its own details:

- **Identifying the session.** Each agent exposes the session identifier differently (an environment variable, a session environment file or a field in the hook input). Without it, sessions get mixed up or calls get lost.
- **Monitor from the hooks, not from the advisor.** Some agents run commands in a sandbox where the advisor cannot write outside its folder. The hooks run outside and read the advisor's answer from the tool output. With that we monitored 100 % of the calls, even when the advisor could not write.
- **Each agent counts tokens differently:**
  - in one, the cache read is included in the input;
  - in another, the cache write is added;
  - in a third, the tokens are only in the transcript file.
- **Configuration formats are unforgiving.** In one agent, a badly nested event makes it ignore the whole hooks file. In another, the user has to approve the hooks, and the approval is lost if their definition changes.
- **Packaged desktop applications** can have their own private copy of the user's data folder. If the monitoring state is kept there, the terminal and the application do not see each other. The fix was to keep it in a folder of the user's profile.

## 5. What is missing to propose it as an extension

1. Finish the field tests with the three agents, including the desktop applications.
2. Fix the log format (version, required fields, size limits, privacy).
3. Decide which part belongs to the protocol (the log format) and which part belongs to each application (the window, the hooks).
4. An example log and an automatic validation, like the rest of the repository.

## 6. Related ideas

The log of a monitored session is the raw material of a **synthetic session** (see [synthetic-sessions.md](synthetic-sessions.md)): a complete session, with every advisor answer verifiable, that can be used to evaluate agents or to train models.
