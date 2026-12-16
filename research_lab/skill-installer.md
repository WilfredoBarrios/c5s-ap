# «Connect to your AI»: installing the skill from the application

> *Versión en español: [skill-installer.es.md](skill-installer.es.md)*

> **Lab.** This already works in two Coding5s applications (Ixim Studio and K'awex), but **it is not part of the specification**. Here we tell how we built it and what we learned, as a reference for whoever implements C5S-AP.

## 1. The problem

For an AI agent to use an application with C5S-AP, it needs that application's skill in the folder where that agent looks for its skills. Doing it by hand takes several commands and knowing the folder and the format of each agent, which also change often. Almost nobody will get it right the first time.

## 2. The idea

A **Tools → «Connect to your AI…»** menu inside the application. It opens a window with one row per agent:
- Claude Code;
- Codex;
- Antigravity;
- **Custom**, for any other agent: you choose the folder or copy the instructions.

The application detects which agents are installed **without running them**, and marks each row as detected, not detected or with a skill from an older version. One button installs, updates or removes each skill.

## 3. The rules we set for ourselves

1. **See before installing.** «See the skill…» shows exactly which files will be written and where. For an update, it also shows the difference with the installed version.
2. **Ask for confirmation** before writing to a global folder of the agent.
3. **Do not overwrite what the user changed.** Before writing, a backup copy is saved, together with the fingerprint (hash) of what was installed:
   - if the installed file no longer matches any published version, the user changed it by hand. Then it is not touched, and «Replace…» is offered with an explanation.
   - It follows the same spirit as C5S-AP's exit code 7: do not overwrite.
4. **The advisor generates the skill.** A read-only advisor command returns the skill text for each agent, and the application writes it in place. That way the skill is never older than the installed advisor, and the advisor still does not write outside its output folder.
5. **Each agent with its own format.** Folders and skill headers change from agent to agent; each one has its adapter.
6. **One logic, two doors.** The same module serves the window and a console command, and it is tested with fake folders, never with the user's real configuration.
7. **Separate from monitoring.** The session viewer hooks are installed from another window, «Developer mode…», with the same rules. Installing the skill does not turn monitoring on.

## 4. What we learned

- Each agent's paths and formats must be checked against its **current** documentation before every release: they change between versions.
- The user does not know what a skills folder is, and does not need to. The window must talk about «connecting» and «your AI», not about paths. Paths are shown only in «See the skill…».
- A short skill works better. The knowledge lives in the advisor, and the skill only teaches the method (one page, as C5S-AP says).
- With the history of fingerprints of the published skills, the application can tell an «older version» (it can update itself) from a «changed by hand» one (it asks before touching it).

## 5. Open questions

1. Should C5S-AP recommend a standard advisor command that generates the skill for each agent, so any application can offer this installer?
2. Is a common format worth it for the fingerprint history of published skills?
3. How should a per-project installation (inside a repository) be handled, compared with a global one?
