"""End-to-end stdio JSON-RPC 2.0 tests for c5s_mcp_bridge.py wrapping both Full and Core reference advisors.

    python examples/mcp-bridge/test_mcp_bridge.py

Standard library only. License: MIT.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIDGE = HERE / "c5s_mcp_bridge.py"
FULL_ADVISOR = HERE.parent / "full-advisor" / "advisor.py"
CORE_ADVISOR = HERE.parent / "minimal-advisor" / "advisor.py"


class McpClient:
    def __init__(self, advisor_path: Path):
        self.proc = subprocess.Popen(
            [sys.executable, str(BRIDGE), "--", sys.executable, str(advisor_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self._id = 0

    def request(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        payload = {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}}
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(json.dumps(payload, ensure_ascii=True) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        assert line, f"Bridge exited unexpectedly: {self.proc.stderr.read() if self.proc.stderr else ''}"
        assert line.isascii(), "MCP stdio output must be ASCII JSON"
        return json.loads(line)

    def notify(self, method: str, params: dict | None = None) -> None:
        payload = {"jsonrpc": "2.0", "method": method, "params": params or {}}
        assert self.proc.stdin
        self.proc.stdin.write(json.dumps(payload, ensure_ascii=True) + "\n")
        self.proc.stdin.flush()

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=10)


def test_full_advisor_bridge() -> list[str]:
    problems = []
    client = McpClient(FULL_ADVISOR)
    try:
        init = client.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}})
        res = init.get("result") or {}
        if (res.get("serverInfo") or {}).get("name") != "tinysched-advisor":
            problems.append(f"unexpected serverInfo: {res.get('serverInfo')}")
        if not res.get("instructions"):
            problems.append("initialize did not return instructions from guide")

        client.notify("notifications/initialized")
        pong = client.request("ping")
        if pong.get("result") != {}:
            problems.append(f"ping failed: {pong}")

        tools = (client.request("tools/list").get("result") or {}).get("tools") or []
        by_name = {t["name"]: t for t in tools}
        expected = {"hello", "guide", "capabilities", "explain", "search", "can", "draft_format", "draft_example", "try", "validate", "build", "sample"}
        if set(by_name) != expected:
            problems.append(f"unexpected Full tools: {sorted(by_name)} != {sorted(expected)}")
        if "about" in by_name:
            problems.append("full-advisor omits about, so bridge should not advertise about")
        if not by_name["validate"]["annotations"]["readOnlyHint"]:
            problems.append("validate should have readOnlyHint=true")
        if by_name["build"]["annotations"]["readOnlyHint"] or not by_name["build"]["annotations"]["destructiveHint"]:
            problems.append("build should have readOnlyHint=false and destructiveHint=true")

        # Read-only call: capabilities + explain
        caps = client.request("tools/call", {"name": "capabilities", "arguments": {"user_lang": "es"}})["result"]
        if caps.get("isError") or not caps["structuredContent"]["ok"]:
            problems.append(f"capabilities failed: {caps}")

        exp = client.request("tools/call", {"name": "explain", "arguments": {"items": ["rooms"], "user_lang": "es"}})["result"]
        if exp.get("isError") or not exp["structuredContent"]["data"]["cards"]:
            problems.append(f"explain failed: {exp}")
        sample_draft = exp["structuredContent"]["data"]["cards"][0]["example"]["draft"]

        # Valid validate via input_text
        val_ok = client.request("tools/call", {"name": "validate", "arguments": {"input_text": sample_draft, "user_lang": "es"}})["result"]
        if val_ok.get("isError") or not val_ok["structuredContent"]["ok"]:
            problems.append(f"validate (valid) failed: {val_ok}")

        # Invalid validate -> isError=true and exit_code=1
        bad_draft = {**sample_draft, "rooms": []}
        val_bad = client.request("tools/call", {"name": "validate", "arguments": {"input_text": bad_draft, "user_lang": "es"}})["result"]
        if not val_bad.get("isError") or val_bad["structuredContent"]["error"]["exit_code"] != 1:
            problems.append(f"validate (invalid) did not set isError=true and exit_code=1: {val_bad}")

        # Build into temp folder + overwrite protection (exit 7) + sample untrusted
        with tempfile.TemporaryDirectory() as tmp:
            built = client.request("tools/call", {"name": "build", "arguments": {"input_text": sample_draft, "out": tmp, "user_lang": "es"}})["result"]
            if built.get("isError") or not built["structuredContent"]["data"]["written"]:
                problems.append(f"build failed: {built}")
            else:
                written = built["structuredContent"]["data"]["written"][0]
                if not Path(written["path"]).is_file():
                    problems.append(f"built file does not exist: {written['path']}")

            again = client.request("tools/call", {"name": "build", "arguments": {"input_text": sample_draft, "out": tmp, "user_lang": "es"}})["result"]
            if not again.get("isError") or again["structuredContent"]["error"]["exit_code"] != 7:
                problems.append(f"build without overwrite did not return exit_code 7: {again}")

        smp = client.request("tools/call", {"name": "sample", "arguments": {"input_text": sample_draft, "user_lang": "es"}})["result"]
        if smp.get("isError") or not (smp["structuredContent"]["data"]["content"].get("untrusted")):
            problems.append(f"sample did not return untrusted content: {smp}")
    finally:
        client.close()
    return problems


def test_core_advisor_bridge() -> list[str]:
    problems = []
    client = McpClient(CORE_ADVISOR)
    try:
        init = client.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}})
        if (init.get("result") or {}).get("serverInfo", {}).get("name") != "tinyunits-advisor":
            problems.append(f"unexpected Core serverInfo: {init}")
        tools = (client.request("tools/list").get("result") or {}).get("tools") or []
        names = {t["name"] for t in tools}
        expected = {"hello", "about", "guide", "capabilities", "explain"}
        if names != expected:
            problems.append(f"unexpected Core tools: {sorted(names)} != {sorted(expected)}")
    finally:
        client.close()
    return problems


def main() -> int:
    p_full = test_full_advisor_bridge()
    print(f"MCP bridge over full-advisor: {'OK' if not p_full else p_full}")
    p_core = test_core_advisor_bridge()
    print(f"MCP bridge over minimal-advisor (Core): {'OK' if not p_core else p_core}")
    failed = bool(p_full or p_core)
    print("RESULT:", "PASS" if not failed else "FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
