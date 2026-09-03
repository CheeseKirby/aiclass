import json
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from prototype import config, main


class FakeCompletions:
    def __init__(self, responses):
        self.responses = list(responses)

    def create(self, **_kwargs):
        return self.responses.pop(0)


class FailingCompletions:
    def __init__(self, error):
        self.error = error

    def create(self, **_kwargs):
        raise self.error


def make_response(content, tool_calls=None):
    message = SimpleNamespace(content=content, tool_calls=tool_calls or [])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def make_tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        type="function",
        function=SimpleNamespace(
            name=name, arguments=json.dumps(arguments, ensure_ascii=False)
        ),
    )


class AgentLoggingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_dir.name) / "project"
        self.project_root.mkdir()
        self.project_root_patch = patch.object(
            config, "PROJECT_ROOT", self.project_root
        )
        self.project_root_patch.start()

    def tearDown(self):
        self.project_root_patch.stop()
        self.temp_dir.cleanup()

    def read_log_records(self):
        log_path = self.project_root / "logs" / "agent-events.jsonl"
        return [
            json.loads(line)
            for line in log_path.read_text(encoding="utf-8").splitlines()
        ]

    def test_log_agent_event_appends_independent_json_lines(self):
        first_error = main.log_agent_event("run-1", "agent_started", task_chars=12)
        second_error = main.log_agent_event(
            "run-1", "agent_finished", status="completed"
        )

        records = self.read_log_records()
        self.assertIsNone(first_error)
        self.assertIsNone(second_error)
        self.assertEqual(
            [record["event"] for record in records], ["agent_started", "agent_finished"]
        )
        self.assertEqual({record["run_id"] for record in records}, {"run-1"})
        datetime.fromisoformat(records[0]["time"])

    def test_sanitize_tool_arguments_hides_sensitive_values(self):
        arguments = {
            "path": ".env",
            "content": "API_KEY=secret-value",
            "old_text": "secret-value",
            "new_text": "new-secret-value",
        }

        safe_arguments = main.sanitize_tool_arguments(arguments)
        serialized = json.dumps(safe_arguments, ensure_ascii=False)

        self.assertEqual(safe_arguments["path"], "[sensitive path]")
        self.assertEqual(safe_arguments["content"]["chars"], len(arguments["content"]))
        self.assertTrue(safe_arguments["content"]["redacted"])
        self.assertNotIn("secret-value", serialized)

    def test_log_write_failure_does_not_raise(self):
        with patch.object(Path, "open", side_effect=OSError("disk full")):
            error = main.log_agent_event("run-1", "agent_started")

        self.assertIn("写入日志失败", error)

    def test_tool_result_status_handles_errors_and_exit_codes(self):
        self.assertEqual(main.tool_result_status("错误：被拒绝"), "error")
        self.assertEqual(main.tool_result_status("exit code：0\nstdout：\nok"), "ok")
        self.assertEqual(
            main.tool_result_status("exit code：2\nstderr：\nfailed"), "error"
        )

    def test_trace_writes_safe_lifecycle_events(self):
        secret_task = "请读取文件，任务里包含 private-task-secret"
        secret_file_content = "private-file-secret"
        api_key = "private-api-key"
        (self.project_root / "README.md").write_text(
            secret_file_content, encoding="utf-8"
        )
        tool_call = make_tool_call("call-1", "read_file", {"path": "README.md"})
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FakeCompletions(
                    [
                        make_response("我先读取文件", [tool_call]),
                        make_response("读取完成"),
                    ]
                )
            )
        )

        with patch.dict(os.environ, {"OPENAI_API_KEY": api_key}):
            trace_text = main.ask_gpt_with_tools_trace(
                client, "test-model", secret_task
            )

        trace = json.loads(trace_text)
        records = self.read_log_records()
        log_text = json.dumps(records, ensure_ascii=False)

        self.assertEqual(
            [record["event"] for record in records],
            [
                "agent_started",
                "llm_response",
                "tool_call",
                "tool_result",
                "llm_response",
                "agent_finished",
            ],
        )
        self.assertEqual({record["run_id"] for record in records}, {trace["run_id"]})
        self.assertNotIn(secret_task, log_text)
        self.assertNotIn(secret_file_content, log_text)
        self.assertNotIn(api_key, log_text)
        self.assertEqual(records[2]["arguments"], {"path": "README.md"})
        self.assertEqual(records[3]["status"], "ok")
        self.assertEqual(records[3]["result_chars"], len(secret_file_content))

    def test_trace_logs_max_steps_finish(self):
        (self.project_root / "README.md").write_text("demo", encoding="utf-8")
        tool_call = make_tool_call("call-1", "read_file", {"path": "README.md"})
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FakeCompletions([make_response("继续读取", [tool_call])])
            )
        )

        trace = json.loads(
            main.ask_gpt_with_tools_trace(client, "test-model", "读取", max_steps=1)
        )
        records = self.read_log_records()

        self.assertIn("达到最大工具调用轮数", trace["final_answer"])
        self.assertEqual(records[-1]["event"], "agent_finished")
        self.assertEqual(records[-1]["status"], "max_steps")

    def test_trace_logs_sanitized_agent_error_and_reraises(self):
        api_key = "private-api-key"
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FailingCompletions(
                    RuntimeError(f"request failed: {api_key}")
                )
            )
        )

        with patch.dict(os.environ, {"OPENAI_API_KEY": api_key}):
            with self.assertRaises(RuntimeError):
                main.ask_gpt_with_tools_trace(client, "test-model", "任务")

        records = self.read_log_records()
        log_text = json.dumps(records, ensure_ascii=False)
        self.assertEqual(records[-1]["event"], "agent_error")
        self.assertEqual(records[-1]["error_type"], "RuntimeError")
        self.assertIn("[hidden api key]", records[-1]["error_message"])
        self.assertNotIn(api_key, log_text)


if __name__ == "__main__":
    unittest.main()
