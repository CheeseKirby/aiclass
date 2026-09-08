"""MCP contract, authentication and installable CLI tests, with no network calls."""

import io
import json
import os
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import patch

from prototype import app, config, mcp, runtime, service, tools
from test_inference import ScriptedClient, response, tool_call


SCHEMA = {
    "type": "object",
    "properties": {"query": {"type": "string"}},
    "required": ["query"],
    "additionalProperties": False,
}


def rpc(result, identifier):
    return (
        json.dumps({"jsonrpc": "2.0", "id": identifier, "result": result}) + "\n"
    ).encode()


def handshake(schema=None):
    return rpc(
        {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}}, 1
    ) + rpc(
        {
            "tools": [
                {"name": "lookup", "inputSchema": SCHEMA if schema is None else schema}
            ]
        },
        3,
    )


class FakeProcess:
    def __init__(self, output):
        self.stdin = io.BytesIO()
        self.stdout = io.BytesIO(output)
        self.killed = False

    def poll(self):
        return 0 if self.killed else None

    def kill(self):
        self.killed = True

    def wait(self, timeout=None):
        return 0


class MCPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)

    def connect(self, output, **kwargs):
        process = FakeProcess(output)
        with patch.object(mcp.subprocess, "Popen", return_value=process) as popen:
            client = mcp.StdioClient(
                [sys.executable],
                cwd=str(self.directory),
                approved_tools={"lookup": SCHEMA},
                **kwargs
            )
        self.addCleanup(client.close)
        return client, process, popen

    def test_initialize_discover_and_call(self):
        client, process, popen = self.connect(
            handshake() + rpc({"content": [{"type": "text", "text": "reference"}]}, 4)
        )
        outcome = client.providers()["mcp_lookup"].call({"query": "topic"})
        self.assertEqual(outcome.text, "reference")
        self.assertEqual(outcome.effects, "none")
        self.assertFalse(popen.call_args.kwargs["shell"])
        self.assertEqual(popen.call_args.kwargs["env"], {})
        messages = [json.loads(line) for line in process.stdin.getvalue().splitlines()]
        self.assertEqual(
            [row["method"] for row in messages],
            ["initialize", "notifications/initialized", "tools/list", "tools/call"],
        )
        self.assertNotIn("id", messages[1])

    def test_server_schema_cannot_expand_host_grant(self):
        process = FakeProcess(handshake({"type": "object"}))
        with patch.object(
            mcp.subprocess, "Popen", return_value=process
        ), self.assertRaises(mcp.MCPError):
            mcp.StdioClient(
                [sys.executable],
                cwd=str(self.directory),
                approved_tools={"lookup": SCHEMA},
            )
        self.assertTrue(process.killed)

    def test_unapproved_tool_is_not_exposed_or_dispatched(self):
        client, process, _ = self.connect(handshake())
        gateway = runtime.ToolGateway(
            tools.ToolContext(self.directory), external=client.providers()
        )
        before = process.stdin.getvalue()
        self.assertEqual(
            gateway.execute("mcp_delete", {}).error_code, "permission_denied"
        )
        self.assertEqual(process.stdin.getvalue(), before)

    def test_invalid_arguments_never_cross_transport(self):
        client, process, _ = self.connect(handshake())
        before = process.stdin.getvalue()
        for args in (
            {},
            {"query": 2},
            {"query": "x", "extra": True},
            {"query": "x" * 8001},
        ):
            self.assertEqual(
                client.providers()["mcp_lookup"].call(args).error_code,
                "invalid_arguments",
            )
        self.assertEqual(process.stdin.getvalue(), before)

    def test_error_and_nontext_results(self):
        cases = (
            (
                {
                    "content": [{"type": "text", "text": "not available"}],
                    "isError": True,
                },
                "external_error",
            ),
            ({"content": [{"type": "image", "data": "ignored"}]}, "external_failure"),
            ({"content": [], "isError": "false"}, "external_failure"),
            ({"content": [{"type": "text", "text": "x" * 16001}]}, "external_failure"),
        )
        for result, code in cases:
            with self.subTest(code=code):
                client, _, _ = self.connect(handshake() + rpc(result, 4))
                self.assertEqual(
                    client.providers()["mcp_lookup"].call({"query": "x"}).error_code,
                    code,
                )

    def test_malformed_wrong_id_oversized_or_disconnected_response(self):
        for output in (
            b"garbage\n",
            rpc({}, 90),
            b"x" * 65537,
            b"",
            b'{"jsonrpc":"2.0","id":4,"error":{"message":"not exposed"}}\n',
        ):
            with self.subTest(output=output[:30]):
                client, process, _ = self.connect(handshake() + output)
                result = client.providers()["mcp_lookup"].call({"query": "x"})
                self.assertEqual(result.recovery, "stop")
                self.assertTrue(process.killed)
                self.assertNotIn("not exposed", result.text)

    def test_notification_flood_is_bounded(self):
        notification = b'{"jsonrpc":"2.0","method":"notifications/message"}\n'
        client, process, _ = self.connect(handshake() + notification * 17)
        self.assertEqual(
            client.providers()["mcp_lookup"].call({"query": "x"}).recovery, "stop"
        )
        self.assertTrue(process.killed)

    def test_pagination(self):
        output = (
            rpc({"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}}, 1)
            + rpc({"tools": [], "nextCursor": "second"}, 3)
            + rpc({"tools": [{"name": "lookup", "inputSchema": SCHEMA}]}, 4)
        )
        client, process, _ = self.connect(output)
        messages = [json.loads(line) for line in process.stdin.getvalue().splitlines()]
        self.assertEqual(messages[-1]["params"], {"cursor": "second"})
        self.assertEqual(set(client.providers()), {"mcp_lookup"})

    def test_timeout_closes_transport_without_retry(self):
        client, process, _ = self.connect(handshake(), timeout=0.05)
        release = threading.Event()
        original_kill = process.kill

        class BlockingPipe:
            def readline(self, size):
                release.wait(2)
                return b""

            def close(self):
                release.set()

        process.stdout.close()
        process.stdout = BlockingPipe()

        def kill():
            original_kill()
            release.set()

        process.kill = kill
        result = client.providers()["mcp_lookup"].call({"query": "x"})
        self.assertEqual(result.error_code, "external_failure")
        self.assertTrue(process.killed)

    def test_invalid_host_configuration_never_launches(self):
        with patch.object(mcp.subprocess, "Popen") as popen:
            for command, approved in (
                (["python"], {"lookup": SCHEMA}),
                ([sys.executable], {}),
                ([sys.executable], {"bad name": SCHEMA}),
                ([sys.executable], {"lookup": {"type": "object"}}),
            ):
                with self.assertRaises(ValueError):
                    mcp.StdioClient(
                        command, cwd=str(self.directory), approved_tools=approved
                    )
            popen.assert_not_called()

    def test_mcp_config_in_task_workspace_rejected(self):
        path = self.directory / "mcp.json"
        path.write_text("{}", encoding="utf-8")
        with patch.object(mcp, "StdioClient") as client, self.assertRaises(ValueError):
            mcp.from_config(path, self.directory)
        client.assert_not_called()

    def test_real_stdio_child_and_model_integration(self):
        # This is a fixed host fixture, never agent-created code or an external service.
        script = self.directory / "fixture.py"
        script.write_text(
            """import json, sys
schema = json.loads(sys.argv[1])
for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    method = request["method"]
    if method == "initialize":
        result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}}
    elif method == "tools/list":
        result = {"tools": [{"name": "lookup", "inputSchema": schema}]}
    else:
        result = {"content": [{"type": "text", "text": "host fixture evidence"}]}
    print(json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": result}), flush=True)
""",
            encoding="utf-8",
        )
        source = self.directory / "source"
        source.mkdir()
        host = runtime.TaskRuntime(self.directory / "host")
        task = host.create(source, "Consult the approved reference")
        with mcp.StdioClient(
            [sys.executable, "-I", "-S", "-u", str(script), json.dumps(SCHEMA)],
            cwd=str(self.directory),
            approved_tools={"lookup": SCHEMA},
        ) as connection:
            client = ScriptedClient(
                response(calls=[tool_call("mcp_lookup", {"query": "topic"})]),
                response(),
            )
            result = host.run(
                task["id"], client, "fixture", external=connection.providers()
            )
            self.assertEqual(result["status"], "unverified")
            self.assertIn(
                "host fixture evidence", client.requests[-1]["messages"][-1]["content"]
            )
        self.assertIsNotNone(connection.process.poll())


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.source = self.base / "source"
        self.source.mkdir()
        (self.source / "main.py").write_text("value = 1\n", encoding="utf-8")
        self.token = "a" * 32
        self.other = "b" * 32
        self.api = service.TaskService(
            self.base / "host",
            {"demo": self.source},
            {self.token: "alice", self.other: "bob"},
            lambda host, task, owner: host.run(
                task, ScriptedClient(response()), "fixture", owner=owner
            ),
        )
        self.addCleanup(self.api.close)

    def request(self, method, path, data=None, **kwargs):
        return self.api.dispatch(
            method,
            path,
            "Bearer " + self.token,
            b"" if data is None else json.dumps(data).encode(),
            **kwargs
        )

    def create(self):
        code, task = self.request(
            "POST", "/tasks", {"project": "demo", "goal": "Inspect"}
        )
        self.assertEqual(code, 201)
        return task

    def test_authentication_before_parsing_or_project_access(self):
        for authorization in (
            None,
            "Bearer wrong",
            "Basic value",
            "Bearer \u4e2d\u6587",
        ):
            code, result = self.api.dispatch(
                "POST", "/tasks", authorization, b"not json"
            )
            self.assertEqual(code, 401)
            self.assertEqual(result, {"error": "unauthorized"})

    def test_weak_token_rejected(self):
        with self.assertRaises(ValueError):
            service.TaskService(
                self.base / "weak", {}, {"short": "local"}, lambda *args: None
            )

    def test_origin_and_oversized_body_rejected(self):
        self.assertEqual(
            self.request("GET", "/tasks", origin="https://untrusted.invalid")[0], 403
        )
        self.assertEqual(
            self.api.dispatch("POST", "/tasks", "Bearer " + self.token, b"x" * 32769)[
                0
            ],
            413,
        )

    def test_no_arbitrary_paths_permissions_or_owner_fields(self):
        for fields in (
            {"project": "../source", "goal": "Inspect"},
            {"project": "demo", "goal": "Inspect", "owner": "bob"},
            {"project": "demo", "goal": "Inspect", "root": str(self.source)},
            {"project": "demo", "goal": "Inspect", "writable": "false"},
            {"project": "demo", "goal": "Inspect", "profile": "invalid"},
        ):
            self.assertEqual(self.request("POST", "/tasks", fields)[0], 400)
        self.assertEqual(
            self.request(
                "POST",
                "/tasks",
                {"project": "demo", "goal": "Inspect", "writable": True},
            )[0],
            403,
        )

    def test_owner_isolation_for_all_task_routes(self):
        task = self.create()
        for method, suffix in (
            ("GET", ""),
            ("GET", "/delivery"),
            ("POST", "/resume"),
            ("POST", "/cancel"),
        ):
            code, result = self.api.dispatch(
                method, "/tasks/" + task["id"] + suffix, "Bearer " + self.other
            )
            self.assertEqual(code, 404)
            self.assertNotIn("root", result)

    def test_create_status_delivery_and_cancel(self):
        task = self.create()
        path = "/tasks/" + task["id"]
        self.assertEqual(self.request("GET", path)[1]["status"], "ready")
        self.assertEqual(self.request("GET", path + "/delivery")[1]["changes"], [])
        self.assertEqual(self.request("POST", path + "/cancel")[0], 200)
        self.assertTrue(self.request("GET", path)[1]["cancelled"])

    def test_schedule_execution_and_terminal_status(self):
        task = self.create()
        finished = threading.Event()
        original = self.api.runner

        def run(*args):
            try:
                original(*args)
            finally:
                finished.set()

        self.api.runner = run
        self.assertEqual(
            self.request("POST", "/tasks/" + task["id"] + "/resume")[0], 202
        )
        self.assertTrue(finished.wait(5))
        result = self.request("GET", "/tasks/" + task["id"])[1]
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["result"]["budget"]["model_calls"], 1)

    def test_worker_limit_and_duplicate_task(self):
        release = threading.Event()
        self.addCleanup(release.set)
        self.api.runner = lambda *args: release.wait(5)
        tasks = [self.create() for _ in range(3)]
        self.assertTrue(self.api.schedule(tasks[0]["id"], "alice"))
        self.assertFalse(self.api.schedule(tasks[0]["id"], "alice"))
        self.assertTrue(self.api.schedule(tasks[1]["id"], "alice"))
        self.assertFalse(self.api.schedule(tasks[2]["id"], "alice"))
        release.set()

    def test_cancel_after_scheduling_is_not_lost(self):
        entered, proceed, finished = (
            threading.Event(),
            threading.Event(),
            threading.Event(),
        )
        self.addCleanup(proceed.set)

        def runner(host, task_id, owner):
            entered.set()
            proceed.wait(5)
            host.run(task_id, ScriptedClient(), "fixture", owner=owner)
            finished.set()

        self.api.runner = runner
        task = self.create()
        self.api.schedule(task["id"], "alice")
        self.assertTrue(entered.wait(5))
        self.api.runtime.cancel(task["id"], "alice")
        proceed.set()
        self.assertTrue(finished.wait(5))
        self.assertTrue(self.api.runtime.status(task["id"], "alice")["cancelled"])
        self.assertIsNone(self.api.runtime.status(task["id"], "alice")["budget"])

    def test_bad_json_and_unknown_routes(self):
        for body in (b"null", b"[]", b"{", b"\xff"):
            self.assertEqual(
                self.api.dispatch("POST", "/tasks", "Bearer " + self.token, body)[0],
                400,
            )
        self.assertEqual(self.request("GET", "/tasks/../state")[0], 404)
        task = self.create()
        self.assertEqual(self.request("POST", "/tasks/" + task["id"])[0], 405)

    def test_provider_error_not_returned(self):
        finished = threading.Event()

        def runner(*args):
            finished.set()
            raise RuntimeError("private provider response")

        self.api.runner = runner
        task = self.create()
        self.api.schedule(task["id"], "alice")
        self.assertTrue(finished.wait(5))
        self.api.close()
        result = self.api.runtime.status(task["id"], "alice")
        self.assertEqual(result["status"], "interrupted")
        self.assertNotIn("private provider response", json.dumps(result))

    def test_http_framing_host_and_auth_without_opening_socket(self):
        api = self.api
        records = []

        class OfflineServer:
            def __init__(self, address, handler):
                self.server_port = address[1]
                self.handler = handler

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def serve_forever(self):
                cases = [
                    ({"Host": "foreign:8765"}, 403),
                    ({"Authorization": "Bearer wrong"}, 401),
                    ({"Transfer-Encoding": "chunked"}, 400),
                    ({"Content-Length": "32769"}, 413),
                    ({"Content-Length": ["0", "0"]}, 400),
                    ({"Origin": "https://untrusted.invalid"}, 403),
                    ({}, 404),
                ]
                for extra, expected in cases:
                    handler = self.handler.__new__(self.handler)
                    handler.server = self
                    handler.headers = Message()
                    headers = {
                        "Host": "127.0.0.1:8765",
                        "Authorization": "Bearer " + "a" * 32,
                        **extra,
                    }
                    for key, values in headers.items():
                        for value in values if isinstance(values, list) else [values]:
                            handler.headers[key] = value
                    handler.rfile = io.BytesIO()
                    handler.wfile = io.BytesIO()
                    handler.command = "GET"
                    handler.path = "/not-found"
                    handler.send_response = lambda status: records.append(status)
                    handler.send_header = lambda *args: None
                    handler.end_headers = lambda: None
                    handler.handle_request()
                    if records[-1] != expected:
                        raise AssertionError((extra, records[-1], expected))

        with patch.object(service, "ThreadingHTTPServer", OfflineServer):
            service.serve(api)
        self.assertEqual(len(records), 7)


class AppTests(unittest.TestCase):
    def test_doctor_is_offline_and_does_not_create_state_or_read_env_file(self):
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "unused"
            output = io.StringIO()
            with patch.dict(os.environ, {}, clear=True), patch.object(
                config, "load_openai_client"
            ) as client, redirect_stdout(output):
                self.assertEqual(app.main(["--state", str(state), "doctor"]), 0)
            client.assert_not_called()
            self.assertFalse(state.exists())
            result = json.loads(output.getvalue())
            self.assertFalse(result["api_key_present"])
            self.assertEqual(result["version"], "0.3.0")

    def test_cli_create_status_memory_and_delivery(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / "source"
            source.mkdir()
            prefix = ["--state", str(base / "host")]
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(
                    app.main(prefix + ["create", str(source), "Inspect"]), 0
                )
            task = json.loads(output.getvalue())
            for operation in (
                ["status", task["id"]],
                ["delivery", task["id"]],
                ["cancel", task["id"]],
                [
                    "memory",
                    "propose",
                    task["id"],
                    "Prefer concise output",
                    "--scope",
                    "user",
                ],
            ):
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(app.main(prefix + operation), 0)

    def test_missing_online_configuration_errors_without_client(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(
            config, "load_openai_client"
        ) as client:
            with self.assertRaises(ValueError):
                app.online_run(None, "unused")
            client.assert_not_called()
