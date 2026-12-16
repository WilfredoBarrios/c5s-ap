# Generic C5S-AP -> MCP bridge

A zero-dependency Python stdio MCP server that wraps **any** C5S-AP 1.0 console advisor binary and exposes its commands as MCP tools following [section 3.2 of the specification](../../spec/c5s-ap-1.0.md#32-mcp-recommended).

Use it when:
- your advisor already speaks the required C5S-AP command-line interface and you want instant MCP support without embedding an MCP library into your binary, or
- you want a runnable reference of how C5S-AP maps to MCP (`initialize` instructions from `guide`, `readOnlyHint`/`destructiveHint` annotations, `structuredContent`, `isError`, and safe UTF-8 temporary files for `--input`).

## Run it

```
python examples/mcp-bridge/c5s_mcp_bridge.py -- python examples/full-advisor/advisor.py
```

Or in an MCP client configuration (`mcp.json`):

```json
{
  "mcpServers": {
    "tinysched": {
      "command": "python",
      "args": [
        "C:\\Path\\To\\c5s-ap\\examples\\mcp-bridge\\c5s_mcp_bridge.py",
        "--",
        "C:\\Path\\To\\your-app-advisor.exe"
      ],
      "env": {"C5S_USER_LANG": "es"}
    }
  }
}
```

## How it works
1. On `initialize`, the bridge runs `hello`, `guide` and (optionally) `about` on the wrapped advisor using `shell=False` and `stdin=DEVNULL`.
2. It exposes Core tools (`hello`, `guide`, `capabilities`, `explain`, plus `about` only when supported) and, when `hello.data.conformance` starts with `full`, adds the Full tools (`search`, `can`, `draft_format`, `draft_example`, `try`, `validate`, `build`, `sample`).
3. Every `tools/call` returns the C5S-AP envelope in both `structuredContent` and text `content`, with `isError: true` whenever `envelope.ok` is `false`.
4. Passing `input_text` writes a UTF-8 temporary file for `--input` (avoiding Windows shell/pipe encoding issues) and deletes it immediately after the call.

## Test it

```
python examples/mcp-bridge/test_mcp_bridge.py
```

Runs end-to-end JSON-RPC 2.0 tests over stdio against both [examples/full-advisor](../full-advisor/) and [examples/minimal-advisor](../minimal-advisor/). Python 3.10 or newer.

## License

MIT (see `LICENSE`).
