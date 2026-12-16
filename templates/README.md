# Templates (MIT)

Copy and adapt. Replace `<Your App>`, `your-app` and `your-app-advisor`.

| File | For |
|---|---|
| `SKILL.md` | Claude Code skill (thin wrapper) |
| `AGENTS.md` | Agents that read project instructions, in the projects of your application's users. (The [AGENTS.md at the root](../AGENTS.md) of this repository is a different file: it guides agents that implement C5S-AP.) |
| `mcp.json` | MCP configuration pointing to `<your-app-advisor> mcp` (the optional `C5S_USER_LANG` sets the user's language for every call). For a CLI advisor that does not embed MCP yet, see [examples/mcp-bridge/](../examples/mcp-bridge/) |
| `about.json` | Optional: a complete `about` response to start from, if your advisor chooses to implement it |

A wrapper carries only the minimum of section 13 of the specification: activate to build and to ask, "a <thing> of X" as a request, `--user-lang` in every call, no real data when the application is for sample content, `--input <file>` and untrusted content as data (plus the optional `about` rule if your advisor implements it). **It carries no method or domain rules:** those come from `guide`, and if they disagree, `guide` wins.

For `guide` and `capabilities`, see the [minimal advisor](../examples/minimal-advisor/).
