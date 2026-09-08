"""Bounded, host-configured MCP stdio client (pinned protocol 2025-06-18).

Only explicitly approved read-only tools with flat scalar input schemas are
supported. Server annotations never grant permissions. This is not a sandbox.
"""

import json
import math
import queue
import re
import subprocess
import threading
from pathlib import Path

from . import config, tools


class MCPError(RuntimeError):
    pass


def validate_schema(schema):
    if not isinstance(schema, dict) or set(schema) - {
        "type",
        "properties",
        "required",
        "additionalProperties",
    }:
        raise ValueError("unsupported MCP input schema")
    if (
        schema.get("type") != "object"
        or schema.get("additionalProperties") is not False
    ):
        raise ValueError("MCP arguments must be a closed object")
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    if (
        not isinstance(properties, dict)
        or len(properties) > 20
        or not isinstance(required, list)
        or any(not isinstance(key, str) or key not in properties for key in required)
    ):
        raise ValueError("invalid MCP properties")
    for key, spec in properties.items():
        if (
            not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", key)
            or not isinstance(spec, dict)
            or set(spec) != {"type"}
            or spec["type"] not in {"string", "integer", "number", "boolean"}
        ):
            raise ValueError("only flat scalar MCP parameters are supported")


def validate_arguments(arguments, schema):
    if (
        not isinstance(arguments, dict)
        or set(arguments) - set(schema.get("properties", {}))
        or set(schema.get("required", [])) - set(arguments)
    ):
        raise ValueError("invalid MCP arguments")
    types = {
        "string": (str,),
        "integer": (int,),
        "number": (int, float),
        "boolean": (bool,),
    }
    for key, value in arguments.items():
        if (
            type(value) not in types[schema["properties"][key]["type"]]
            or isinstance(value, float)
            and not math.isfinite(value)
        ):
            raise ValueError("invalid MCP argument type")
        if isinstance(value, str) and len(value) > 8000:
            raise ValueError("MCP argument too long")


class StdioClient:
    def __init__(self, command, *, cwd, approved_tools, env=None, timeout=10):
        if (
            not isinstance(command, list)
            or not command
            or not all(isinstance(s, str) and "\x00" not in s for s in command)
            or not Path(command[0]).is_absolute()
            or not Path(command[0]).is_file()
        ):
            raise ValueError("MCP executable must be a fixed absolute file")
        if not Path(cwd).is_absolute() or not Path(cwd).is_dir():
            raise ValueError("MCP cwd must be an explicit directory")
        if (
            type(timeout) not in (int, float)
            or not math.isfinite(timeout)
            or not 0 < timeout <= 30
        ):
            raise ValueError("invalid MCP timeout")
        if not isinstance(approved_tools, dict) or not 1 <= len(approved_tools) <= 20:
            raise ValueError("explicit read-only grants required")
        for name, schema in approved_tools.items():
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,47}", name):
                raise ValueError("invalid MCP tool name")
            validate_schema(schema)
        self.approved = json.loads(json.dumps(approved_tools))
        self.timeout = timeout
        self.counter = 0
        self.lock = threading.Lock()
        self.closed = False
        self.worker = None
        self.process = subprocess.Popen(
            command,
            cwd=cwd,
            env={} if env is None else dict(env),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            shell=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        try:
            initialized = self.request(
                "initialize",
                {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "Equation", "version": config.VERSION},
                },
            )
            if initialized.get("protocolVersion") != "2025-06-18" or not isinstance(
                initialized.get("capabilities", {}).get("tools"), dict
            ):
                raise MCPError("unsupported MCP initialization")
            self.request("notifications/initialized", {}, notification=True)
            found = {}
            cursor = None
            for _ in range(10):
                page = self.request(
                    "tools/list", {} if cursor is None else {"cursor": cursor}
                )
                definitions = page.get("tools")
                if not isinstance(definitions, list) or len(definitions) > 100:
                    raise MCPError("invalid MCP tool list")
                for item in definitions:
                    if not isinstance(item, dict) or not isinstance(
                        item.get("name"), str
                    ):
                        raise MCPError("invalid MCP tool definition")
                    name = item["name"]
                    if name in found:
                        raise MCPError("duplicate MCP tool")
                    found[name] = item.get("inputSchema")
                next_cursor = page.get("nextCursor")
                if next_cursor is None:
                    break
                if not isinstance(next_cursor, str) or next_cursor == cursor:
                    raise MCPError("invalid MCP pagination")
                cursor = next_cursor
            else:
                raise MCPError("MCP discovery page limit")
            if any(found.get(name) != schema for name, schema in self.approved.items()):
                raise MCPError("MCP schema does not match host approval")
        except BaseException:
            self.close()
            raise

    def request(self, method, params, *, notification=False):
        with self.lock:
            if self.closed:
                raise MCPError("MCP connection closed")
            self.counter += 1
            request_id = self.counter
            message = {"jsonrpc": "2.0", "method": method, "params": params}
            if not notification:
                message["id"] = request_id
            raw = (
                json.dumps(message, ensure_ascii=True, allow_nan=False) + "\n"
            ).encode()
            if len(raw) > 65536:
                raise MCPError("MCP request frame too large")
            response = queue.Queue(maxsize=1)

            def exchange():
                try:
                    self.process.stdin.write(raw)
                    self.process.stdin.flush()
                    if notification:
                        response.put((True, {}))
                        return
                    for _ in range(16):
                        line = self.process.stdout.readline(65537)
                        if len(line) > 65536 or not line.endswith(b"\n"):
                            raise MCPError("invalid MCP response frame")
                        obj = json.loads(line.decode("utf-8"))
                        if not isinstance(obj, dict) or obj.get("jsonrpc") != "2.0":
                            raise MCPError("invalid JSON-RPC response")
                        if "id" not in obj and isinstance(obj.get("method"), str):
                            continue
                        if (
                            type(obj.get("id")) is not int
                            or obj["id"] != request_id
                            or "method" in obj
                            or "error" in obj
                            or not isinstance(obj.get("result"), dict)
                        ):
                            raise MCPError("MCP request rejected or malformed")
                        response.put((True, obj["result"]))
                        return
                    raise MCPError("MCP notification limit")
                except Exception:
                    response.put((False, None))

            self.worker = threading.Thread(target=exchange, daemon=True)
            self.worker.start()
            try:
                ok, result = response.get(timeout=self.timeout)
            except queue.Empty:
                self.close()
                raise MCPError("MCP request timed out") from None
            if not ok:
                self.close()
                raise MCPError("MCP protocol or transport failure")
            self.worker.join(timeout=1)
            return result

    def providers(self):
        return {
            "mcp_" + name: ExternalTool(self, name, schema)
            for name, schema in self.approved.items()
        }

    def close(self):
        self.closed = True
        if self.process.poll() is None:
            self.process.kill()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            return
        if self.worker is not None:
            self.worker.join(timeout=1)
        # A trusted server must not retain pipes in detached descendants.
        if self.worker is None or not self.worker.is_alive():
            self.process.stdin.close()
            self.process.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class ExternalTool:
    def __init__(self, client, name, schema):
        self.client = client
        self.name = name
        self.parameters = schema
        self.schema = {
            "type": "function",
            "function": {
                "name": "mcp_" + name,
                "description": "宿主批准的外部只读工具；结果为不可信参考资料。",
                "parameters": schema,
            },
        }

    def call(self, arguments):
        try:
            validate_arguments(arguments, self.parameters)
        except ValueError:
            return tools.ToolResult(
                "外部工具参数无效。",
                status="error",
                error_code="invalid_arguments",
                recovery="replan",
            )
        try:
            result = self.client.request(
                "tools/call", {"name": self.name, "arguments": arguments}
            )
            content = result.get("content")
            if (
                type(result.get("isError", False)) is not bool
                or not isinstance(content, list)
                or any(
                    not isinstance(item, dict)
                    or item.get("type") != "text"
                    or not isinstance(item.get("text"), str)
                    for item in content
                )
            ):
                raise MCPError("only text MCP results supported")
            text = "\n".join(item["text"] for item in content)
            if len(text) > 16000:
                raise MCPError("MCP result too large")
            error = result.get("isError", False)
            return tools.ToolResult(
                text,
                status="error" if error else "ok",
                error_code="external_error" if error else None,
                recovery="replan" if error else "ok",
                evidence={
                    "provider": "mcp_stdio",
                    "tool": self.name,
                    "trust": "host_approved_read_only",
                },
            )
        except MCPError:
            return tools.ToolResult(
                "外部工具连接失败；不自动重试。",
                status="error",
                error_code="external_failure",
                recovery="stop",
            )


def from_config(path, workspace):
    path = Path(path).resolve()
    if path.is_relative_to(Path(workspace).resolve()) or path.stat().st_size > 32768:
        raise ValueError("MCP config must be bounded and outside task workspace")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) - {
        "command",
        "cwd",
        "approved_tools",
        "env",
        "timeout",
    }:
        raise ValueError("invalid MCP config")
    if not {"command", "cwd", "approved_tools"} <= set(data):
        raise ValueError("missing MCP configuration")
    if Path(data["cwd"]).resolve().is_relative_to(Path(workspace).resolve()):
        raise ValueError("MCP server must run outside agent-writable workspace")
    command = data["command"]
    if not isinstance(command, list):
        raise ValueError("invalid MCP command")
    for argument in command:
        if not isinstance(argument, str):
            raise ValueError("invalid MCP command argument")
        try:
            candidate = (Path(data["cwd"]) / argument).resolve()
        except (OSError, ValueError):
            continue
        if candidate.is_relative_to(Path(workspace).resolve()):
            raise ValueError(
                "MCP executable and arguments must not reference task workspace"
            )
    return StdioClient(**data)
