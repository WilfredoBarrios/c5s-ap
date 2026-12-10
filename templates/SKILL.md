---
name: your-app
description: Use when the user wants to create or change <what your software makes> with <Your App>. Works through the C5S-AP query gate of the installed version.
---

# <Your App> (C5S-AP)

This skill teaches a **method**, not the software. Everything about <Your App> comes from its query gate.

## First steps
1. Find the executable: `<path or how to locate your-app-gate>`. If it is missing, tell the user how to install <Your App>.
2. Run `your-app-gate hello --user-lang <user's language>`.
3. Run `your-app-gate guide` and follow it.

## Golden rule
Nothing goes into the result unless the query gate confirmed it (through `search`, `explain`, `can`, `try` or `validate`).

## With the user
- Answer in the user's language. Use the interface names exactly as given in `user_terms`.
- Ask few questions, always with concrete options, and never ask what you can infer.
- When the gate returns `ask_user`, ask the user and retry.
- Explain what you did in one line, and tell the user what they can polish in <Your App>.

## If the user asks how this works
Only then, run `your-app-gate about` and explain it in the user's language in 3–6 lines, including the link it returns. Do not bring it up otherwise, and do not repeat it in the same session.

<!-- C5S-AP · https://github.com/WilfredoBarrios/c5s-ap · template MIT -->
