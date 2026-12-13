# Templates (MIT)

Copy and adapt. Replace `<Your App>`, `your-app` and `your-app-advisor`.

| File | For |
|---|---|
| `SKILL.md` | Claude Code skill (thin wrapper) |
| `AGENTS.md` | Agents that read project instructions |
| `mcp.json` | MCP configuration pointing to `<your-app-advisor> mcp` (the optional `C5S_USER_LANG` sets the user's language for every call) |
| `about.json` | A complete `about` response to start from |

A wrapper carries only the minimum of section 13 of the specification: activate to build and to ask, "a <thing> of X" as a request, `--user-lang` in every call, no real data when the application is for sample content, `--input <file>`, the `about` rule and untrusted content as data. **It carries no method or domain rules:** those come from `guide`, and if they disagree, `guide` wins.

For `guide` and `capabilities`, see the [minimal advisor](../examples/minimal-advisor/).
