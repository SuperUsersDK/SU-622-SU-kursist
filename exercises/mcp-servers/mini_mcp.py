"""A minimal MCP server over stdio, using only the standard library.

MCP is JSON-RPC 2.0: one JSON message per line on stdin/stdout. This module
implements just enough of the protocol for tools: initialize, tools/list and
tools/call. It exists so the course servers run without installing anything,
and so participants can read the whole protocol in one screen.

Usage:

    server = Server("name", "1.0.0")

    @server.tool("Description shown to the model", {"city": {"type": "string"}})
    def get_weather(city: str) -> str:
        return "..."

    server.run()
"""

import json
import sys
import traceback
from collections.abc import Callable

# Protocol versions this server can speak. If the client asks for one of them we
# answer with the same; otherwise we answer with ours and let the client decide.
SUPPORTED_PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL_VERSION = "2025-06-18"


class RpcError(Exception):
    """A JSON-RPC error that is sent back to the client."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class Server:
    def __init__(self, name: str, version: str):
        self.name = name
        self.version = version
        self.tools: dict[str, tuple[dict, Callable[..., str]]] = {}

    def tool(self, description: str, properties: dict, required: list[str] | None = None):
        """Register a function as an MCP tool. The function returns text."""

        def register(func: Callable[..., str]):
            self.tools[func.__name__] = (
                {
                    "name": func.__name__,
                    "description": description,
                    "inputSchema": {
                        "type": "object",
                        "properties": properties,
                        "required": required if required is not None else list(properties),
                    },
                },
                func,
            )
            return func

        return register

    # ------------------------------------------------------------ protocol

    def handle(self, message: dict) -> dict:
        method = message.get("method")
        params = message.get("params") or {}

        if method == "initialize":
            requested = params.get("protocolVersion")
            return {
                "protocolVersion": requested if requested in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": self.name, "version": self.version},
            }
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": [spec for spec, _ in self.tools.values()]}
        if method == "tools/call":
            name = params.get("name")
            if name not in self.tools:
                raise RpcError(-32602, f"Unknown tool: {name}")
            _, func = self.tools[name]
            try:
                text = str(func(**(params.get("arguments") or {})))
                return {"content": [{"type": "text", "text": text}], "isError": False}
            except Exception as error:  # noqa: BLE001 - report tool errors to the model, not as protocol errors
                return {"content": [{"type": "text", "text": f"Error: {error}"}], "isError": True}
        raise RpcError(-32601, f"Method not found: {method}")

    def reply_to(self, line: str) -> dict | None:
        """The reply to one line from the client, or None when no reply is due."""
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if not isinstance(message, dict):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        if "id" not in message or "method" not in message:
            return None  # a notification (e.g. notifications/initialized) or a reply from the client
        reply = {"jsonrpc": "2.0", "id": message["id"]}
        try:
            reply["result"] = self.handle(message)
        except RpcError as error:
            reply["error"] = {"code": error.code, "message": error.message}
        except Exception:  # noqa: BLE001 - any bug becomes an Internal error reply, logged to stderr
            traceback.print_exc(file=sys.stderr)  # stderr is the server's log
            reply["error"] = {"code": -32603, "message": "Internal error"}
        return reply

    def run(self) -> None:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        for line in sys.stdin:
            if not line.strip():
                continue
            reply = self.reply_to(line)
            if reply is not None:
                sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
                sys.stdout.flush()
