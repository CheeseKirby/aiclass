import json
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from prototype import config, main


class FakeCompletions:
    def __init__(self, responses=None, error=None):
        self.responses = list(responses or [])
        self.error = error

    def create(self, **_kwargs):
        if self.error is not None:
            raise self.error
        return self.responses.pop(0)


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


class ErrorRecoveryTests(unittest.TestCase):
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

    def test_classifies_success_as_ok(self):
        self.assertEqual(main.classify_failure("读取成功"), "ok")
        self.assertEqual(main.classify_failure("exit code：0\nstdout：\nok"), "ok")
        self.assertEqual(
            main.classify_failure("文档示例：HTTP 503 Service Unavailable"), "ok"
        )
        self.assertEqual(main.classify_failure("README 中解释了 blocked 的含义"), "ok")

    def test_classifies_temporary_api_failures_as_retry(self):
        for result in [
            "错误：HTTP 429 Too Many Requests",
            "错误：HTTP 503 Service Unavailable",
            "错误：connection reset by peer",
        ]:
            with self.subTest(result=result):
                self.assertEqual(main.classify_failure(result), "retry")

    def test_classifies_tool_failures_as_replan(self):
        for result in [
            "错误：文件太大，当前限制是 20000 字节。",
            "错误：没有找到 old_text，文件未修改。",
            "错误：命令超时，当前限制是 10 秒。",
            "exit code：2\nstderr：\nsyntax error",
        ]:
            with self.subTest(result=result):
                self.assertEqual(main.classify_failure(result), "replan")

    def test_classifies_security_failures_as_stop(self):
        for result in [
            "错误：不允许读取 .env、api.txt 这类敏感文件。",
            "错误：只能修改当前项目目录里的文件。",
            "错误：命令里不允许使用 &&。",
            "错误：Your request was blocked.",
            "错误：HTTP 403 Forbidden",
        ]:
            with self.subTest(result=result):
                self.assertEqual(main.classify_failure(result), "stop")

    def test_trace_records_replan_for_tool_failure(self):
        tool_call = make_tool_call("call-1", "read_file", {"path": "missing.txt"})
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FakeCompletions(
                    responses=[
                        make_response("先读文件", [tool_call]),
                        make_response("文件不存在，已停止"),
                    ]
                )
            )
        )

        trace = json.loads(
            main.ask_gpt_with_tools_trace(client, "test-model", "读取文件")
        )
        records = self.read_log_records()
        tool_result_record = next(
            record for record in records if record["event"] == "tool_result"
        )

        self.assertEqual(trace["rounds"][0]["tool_calls"][0]["recovery"], "replan")
        self.assertEqual(tool_result_record["recovery"], "replan")

    def test_trace_records_retry_for_temporary_api_error(self):
        client = SimpleNamespace(
            chat=SimpleNamespace(
                completions=FakeCompletions(
                    error=RuntimeError("HTTP 503 Service Unavailable")
                )
            )
        )

        with self.assertRaises(RuntimeError):
            main.ask_gpt_with_tools_trace(client, "test-model", "任务")

        records = self.read_log_records()
        self.assertEqual(records[-1]["event"], "agent_error")
        self.assertEqual(records[-1]["recovery"], "retry")

    def test_classify_failure_cli(self):
        output = io.StringIO()
        argv = ["main.py", "--classify-failure", "错误：文件太大"]

        with patch.object(config, "load_project_env"):
            with patch.object(
                config,
                "load_openai_client",
                side_effect=AssertionError("缺少命令行入口"),
            ):
                with patch.object(sys, "argv", argv):
                    with redirect_stdout(output):
                        main.main()

        self.assertEqual(output.getvalue().strip(), "replan")


if __name__ == "__main__":
    unittest.main()
