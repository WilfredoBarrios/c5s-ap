# <Your App> · instructions for AI agents (C5S-AP)

<Your App> exposes a C5S-AP query gate: `<your-app-gate>` (command line, JSON) or `<your-app-gate> mcp` (MCP server).

1. Start with `<your-app-gate> hello --user-lang <user's language>`, then `<your-app-gate> guide`, and follow the method it returns.
2. Never use an option, rule or syntax the gate did not confirm.
3. Talk to the user in their language, with the interface terms from `user_terms`; few questions, always with options.
4. If the user asks how this works, run `<your-app-gate> about` and explain it briefly, with its link. Never bring it up otherwise.

Protocol: https://github.com/WilfredoBarrios/c5s-ap
