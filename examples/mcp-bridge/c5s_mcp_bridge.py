"""Generic C5S-AP 1.0 -> MCP stdio bridge (section 3.2 of the specification).

Wraps any C5S-AP console advisor binary and exposes its commands as an MCP server over stdio (JSON-RPC 2.0),
dynamically adapting its tool list to the advisor's declared conformance level (core or full).

Usage:
    python c5s_mcp_bridge.py -- <advisor-executable> [fixed-args...]

Example:
    python c5s_mcp_bridge.py -- python examples/full-advisor/advisor.py

Standard library only. License: MIT (see LICENSE). Copyright (c) 2026 Wilfredo Barrios / Coding5s.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SUPPORTED_MCP_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")


def _common_lang_props() -> dict:
    return {
        "user_lang": {
            "type": "string",
            "description": "BCP 47 language tag for the conversation (e.g. 'en', 'es', 'es-GT'). Defaults to C5S_USER_LANG or 'en'.",
        },
        "ui_lang": {
            "type": "string",
            "description": "Optional BCP 47 language tag of the user's interface screen (for user_terms).",
        },
    }


def _draft_input_props() -> dict:
    return {
        "input_text": {
            "description": "Draft content (string or JSON object). Written by the bridge to a UTF-8 temporary file for --input.",
        },
        "input_path": {
            "type": "string",
            "description": "Path to an existing UTF-8 draft file to pass as --input <file>.",
        },
    }


def _tool_def(name: str, description: str, extra_props: dict, required: list[str],
              read_only: bool, destructive: bool = False) -> dict:
    props = {**_common_lang_props(), **extra_props}
    schema: dict = {"type": "object", "properties": props}
    if required:
        schema["required"] = required
    return {
        "name": name,
        "description": description,
        "inputSchema": schema,
        "annotations": {
            "readOnlyHint": read_only,
            "destructiveHint": destructive,
        },
    }


class C5SMcpBridge:
    def __init__(self, advisor_cmd: list[str], default_lang: str | None = None):
        if not advisor_cmd:
            raise ValueError("advisor_cmd must not be empty")
        self.advisor_cmd = list(advisor_cmd)
        self.default_lang = default_lang or os.environ.get("C5S_USER_LANG") or "en"
        self.timeout_s = 30.0
        self.app_info = {"name": "c5s-ap-advisor", "version": "1.0.0"}
        self.conformance = "core"
        self.has_about = False
        self.has_sample = False
        self.instructions = ""
        self._discovered = False

    def _run_advisor(self, args: list[str]) -> dict:
        try:
            proc = subprocess.run(
                self.advisor_cmd + args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=False,
                timeout=self.timeout_s,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {
                "c5s_ap": "1.0",
                "app": self.app_info,
                "command": args[0] if args else "(none)",
                "ok": False,
                "data": None,
                "error": {
                    "code": "C5S-ENV-001",
                    "message": f"Failed to run advisor: {type(exc).__name__}",
                    "suggestion": "Verify the advisor executable path and permissions, then retry.",
                    "path": None,
                    "related": [],
                    "exit_code": 6,
                },
                "ask_user": None,
                "diagnostics": [{
                    "severity": "error",
                    "code": "C5S-ENV-001",
                    "message": f"Failed to run advisor: {type(exc).__name__}",
                    "suggestion": "Verify the advisor executable path and permissions, then retry.",
                    "path": None,
                    "related": [],
                }],
                "user_terms": {"lang": "en", "hash": "0", "terms": {}},
                "next": None,
                "elapsed_ms": 0,
            }
        raw = proc.stdout.decode("utf-8", "replace").strip()
        try:
            return json.loads(raw)
        except ValueError:
            return {
                "c5s_ap": "1.0",
                "app": self.app_info,
                "command": args[0] if args else "(none)",
                "ok": False,
                "data": None,
                "error": {
                    "code": "C5S-INT-001",
                    "message": "The advisor returned non-JSON stdout.",
                    "suggestion": "Check the advisor binary outside MCP; stdout must be one ASCII JSON object.",
                    "path": None,
                    "related": [],
                    "exit_code": 8,
                },
                "ask_user": None,
                "diagnostics": [{
                    "severity": "error",
                    "code": "C5S-INT-001",
                    "message": "The advisor returned non-JSON stdout.",
                    "suggestion": "Check the advisor binary outside MCP; stdout must be one ASCII JSON object.",
                    "path": None,
                    "related": [],
                }],
                "user_terms": {"lang": "en", "hash": "0", "terms": {}},
                "next": None,
                "elapsed_ms": 0,
            }

    def discover(self) -> None:
        if self._discovered:
            return
        hello = self._run_advisor(["hello", "--user-lang", self.default_lang])
        if hello.get("ok"):
            self.app_info = hello.get("app") or self.app_info
            data = hello.get("data") or {}
            self.conformance = str(data.get("conformance") or "core")
            timeout_ms = (data.get("limits") or {}).get("timeout_ms")
            if isinstance(timeout_ms, int) and timeout_ms > 0:
                self.timeout_s = max(5.0, (timeout_ms / 1000.0) * 2.0)

        guide = self._run_advisor(["guide", "--user-lang", self.default_lang])
        if guide.get("ok"):
            sections = (guide.get("data") or {}).get("sections") or {}
            parts = []
            for key in ("golden_rule", "cycle", "every_call", "leave_to_interface"):
                val = sections.get(key)
                if isinstance(val, str) and val.strip():
                    parts.append(f"{key}: {val.strip()}")
            self.instructions = " ".join(parts)

        about = self._run_advisor(["about", "--user-lang", self.default_lang])
        self.has_about = bool(about.get("ok"))
        self.has_sample = self.conformance.startswith("full")
        self._discovered = True

    def list_tools(self) -> list[dict]:
        self.discover()
        tools = [
            _tool_def("hello", "Greet the advisor and fetch conformance level, limits, draft versions and full user_terms.", {}, [], True),
            _tool_def("guide", "Fetch the method, golden rule and conversation rules for this application.",
                      {"topic": {"type": "string", "description": "Optional guide section name."}}, [], True),
            _tool_def("capabilities", "List the top-level topics the application supports and the capabilities hash.", {}, [], True),
            _tool_def("explain", "Fetch verified cards with options, rules and working examples for one or more items.",
                      {"items": {"type": "array", "items": {"type": "string"}, "minItems": 1, "description": "One or more item names."}},
                      ["items"], True),
        ]
        if self.has_about:
            tools.append(_tool_def("about", "Optional: explain C5S-AP only when the user asks how this works.", {}, [], True))
        if self.conformance.startswith("full"):
            tools.extend([
                _tool_def("search", "Map a user intent (in any supported language) to relevant items.",
                          {"intent": {"type": "string", "description": "What the user wants to accomplish."}}, ["intent"], True),
                _tool_def("can", "Ask whether a task is supported (yes, partial, or no with an alternative).",
                          {"task": {"type": "string", "description": "Task to verify against the installed application."}}, ["task"], True),
                _tool_def("draft_format", "Show the draft format, version and structural rules.", {}, [], True),
                _tool_def("draft_example", "Return a verified example draft for a topic.",
                          {"topic": {"type": "string", "description": "Optional topic name."}}, [], True),
                _tool_def("try", "Test a draft or fragment without writing any files.",
                          {**_draft_input_props(), "at": {"type": "string", "description": "Optional JSON Pointer for a fragment."}},
                          [], True),
                _tool_def("validate", "Validate a complete draft and rehearse compilation without writing any files.",
                          _draft_input_props(), [], True),
                _tool_def("build", "Build the validated draft into an output folder (writes atomically; exits 7 without overwrite).",
                          {
                              **_draft_input_props(),
                              "out": {"type": "string", "description": "Target output folder path (--out <folder>)."},
                              "overwrite": {"type": "boolean", "description": "Allow replacing existing files (ask the user first)."},
                          },
                          ["out"], read_only=False, destructive=True),
                _tool_def("sample", "Generate a small untrusted sample from a validated draft (optionally writing to --out).",
                          {
                              **_draft_input_props(),
                              "out": {"type": "string", "description": "Optional output folder path (--out <folder>)."},
                              "overwrite": {"type": "boolean", "description": "Allow replacing existing sample files."},
                              "limit": {"type": "integer", "minimum": 1, "description": "Maximum number of sample rows/entries."},
                          },
                          [], read_only=False, destructive=True),
            ])
        return tools

    def call_tool(self, name: str, arguments: dict | None) -> dict:
        self.discover()
        known = {t["name"] for t in self.list_tools()}
        if name not in known:
            raise KeyError(f"Unknown tool '{name}'")
        args = arguments if isinstance(arguments, dict) else {}
        user_lang = str(args.get("user_lang") or self.default_lang)
        ui_lang = args.get("ui_lang")

        cli: list[str] = []
        tmp_file: Path | None = None
        try:
            if name in ("hello", "about", "capabilities"):
                cli = [name]
            elif name == "guide":
                cli = ["guide"]
                if args.get("topic"):
                    cli += ["--topic", str(args["topic"])]
            elif name == "explain":
                items = args.get("items") or []
                if isinstance(items, str):
                    items = [items]
                cli = ["explain"] + [str(i) for i in items]
            elif name == "search":
                cli = ["search", str(args.get("intent") or "")]
            elif name == "can":
                cli = ["can", str(args.get("task") or "")]
            elif name == "draft_format":
                cli = ["draft", "format"]
            elif name == "draft_example":
                cli = ["draft", "example"]
                if args.get("topic"):
                    cli += ["--topic", str(args["topic"])]
            elif name in ("try", "validate", "build", "sample"):
                cli = [name]
                input_path = args.get("input_path")
                if input_path:
                    cli += ["--input", str(input_path)]
                elif "input_text" in args and args["input_text"] is not None:
                    raw_val = args["input_text"]
                    text = raw_val if isinstance(raw_val, str) else json.dumps(raw_val, ensure_ascii=True)
                    fd, tmp_name = tempfile.mkstemp(prefix="c5s-mcp-", suffix=".json")
                    tmp_file = Path(tmp_name)
                    with os.fdopen(fd, "wb") as handle:
                        handle.write(text.encode("utf-8"))
                    cli += ["--input", str(tmp_file)]
                if name == "try" and args.get("at"):
                    cli += ["--at", str(args["at"])]
                if name in ("build", "sample") and args.get("out"):
                    cli += ["--out", str(args["out"])]
                if name in ("build", "sample") and args.get("overwrite"):
                    cli.append("--overwrite")
                if name == "sample" and args.get("limit") is not None:
                    cli += ["--limit", str(args["limit"])]

            cli += ["--user-lang", user_lang]
            if ui_lang:
                cli += ["--ui-lang", str(ui_lang)]

            envelope = self._run_advisor(cli)
        finally:
            if tmp_file and tmp_file.exists():
                try:
                    tmp_file.unlink()
                except OSError:
                    pass

        return {
            "content": [{"type": "text", "text": json.dumps(envelope, ensure_ascii=True)}],
            "structuredContent": envelope,
            "isError": not bool(envelope.get("ok")),
        }

    def handle_message(self, msg: dict) -> dict | None:
        method = msg.get("method")
        msg_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no id and expect no reply
        if msg_id is None:
            return None

        try:
            if method == "initialize":
                self.discover()
                requested = params.get("protocolVersion")
                version = requested if requested in SUPPORTED_MCP_VERSIONS else SUPPORTED_MCP_VERSIONS[0]
                result: dict = {
                    "protocolVersion": version,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": self.app_info,
                }
                if self.instructions:
                    result["instructions"] = self.instructions
                return {"jsonrpc": "2.0", "id": msg_id, "result": result}

            if method == "ping":
                return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

            if method == "tools/list":
                return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": self.list_tools()}}

            if method == "tools/call":
                tool_name = params.get("name")
                if not isinstance(tool_name, str) or not tool_name:
                    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32602, "message": "Missing tool name"}}
                try:
                    res = self.call_tool(tool_name, params.get("arguments"))
                except KeyError as exc:
                    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32602, "message": str(exc)}}
                return {"jsonrpc": "2.0", "id": msg_id, "result": res}

            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": f"Internal error: {type(exc).__name__}"}}

    def serve_stdio(self) -> int:
        for line in sys.stdin:
            text = line.strip()
            if not text:
                continue
            try:
                msg = json.loads(text)
            except ValueError:
                reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
                sys.stdout.write(json.dumps(reply, ensure_ascii=True) + "\n")
                sys.stdout.flush()
                continue
            reply = self.handle_message(msg)
            if reply is not None:
                sys.stdout.write(json.dumps(reply, ensure_ascii=True) + "\n")
                sys.stdout.flush()
        return 0


def parse_cli(argv: list[str]) -> list[str]:
    if "--" in argv:
        idx = argv.index("--")
        cmd = argv[idx + 1:]
    else:
        cmd = list(argv)
    if not cmd:
        sys.stderr.write("Usage: python c5s_mcp_bridge.py -- <advisor-command> [args...]\n")
        sys.exit(2)
    return cmd


def main(argv: list[str] | None = None) -> int:
    cmd = parse_cli(sys.argv[1:] if argv is None else argv)
    return C5SMcpBridge(cmd).serve_stdio()


if __name__ == "__main__":
    sys.exit(main())
