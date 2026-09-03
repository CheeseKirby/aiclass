import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from prototype import agent, config, main, tools


class CliRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.project_root = Path(self.temp_dir.name) / "project"
        self.project_root.mkdir()
        (self.project_root / "README.md").write_text(
            "Equation demo\nkeyword line\n",
            encoding="utf-8",
        )

        root_patch = patch.object(config, "PROJECT_ROOT", self.project_root)
        env_file_patch = patch.object(config, "ENV_FILE", self.project_root / ".env")
        root_patch.start()
        env_file_patch.start()
        self.addCleanup(root_patch.stop)
        self.addCleanup(env_file_patch.stop)

    def invoke_cli(self, *arguments):
        output = io.StringIO()
        with patch.object(sys, "argv", ["main.py", *arguments]):
            with redirect_stdout(output):
                main.main()
        return output.getvalue().strip()

    def test_equation_identity_and_interactive_banner(self):
        env = {key: "" for key in main.CONFIG_KEYS}
        env["OPENAI_API_STYLE"] = "responses"
        with patch.dict(os.environ, env):
            with patch.object(config, "load_openai_client", return_value=object()):
                with patch("builtins.input", return_value="quit"):
                    output = self.invoke_cli()

        self.assertEqual(main.AGENT_NAME, "Equation")
        self.assertIn("Equation", main.SYSTEM_INSTRUCTIONS)
        self.assertIn("Equation - Coding Agent", output)
        self.assertNotIn("学习助手", main.SYSTEM_INSTRUCTIONS)
        self.assertNotIn("第 1 阶段", main.SYSTEM_INSTRUCTIONS)

    def test_config_status_reports_presence_without_exposing_secret(self):
        env = {key: "" for key in main.CONFIG_KEYS}
        env["OPENAI_API_KEY"] = "private-api-key"
        env["OPENAI_MODEL"] = "test-model"
        with patch.dict(os.environ, env):
            status = json.loads(self.invoke_cli("--config-status"))

        self.assertEqual(status["OPENAI_API_KEY"], "set")
        self.assertEqual(status["OPENAI_MODEL"], "test-model")
        self.assertNotIn("private-api-key", json.dumps(status))

    def test_tool_schema_contract(self):
        schemas = json.loads(self.invoke_cli("--show-tools"))
        self.assertEqual(
            [schema["name"] for schema in schemas],
            [
                "list_files",
                "read_file",
                "search_text",
                "write_file",
                "replace_text",
                "run_command",
            ],
        )

    def test_read_only_cli_contract(self):
        self.assertIn("README.md", self.invoke_cli("--list-files"))
        self.assertEqual(
            self.invoke_cli("--read-file", "README.md"),
            "Equation demo\nkeyword line",
        )
        self.assertIn(
            "README.md:2: keyword line",
            self.invoke_cli("--search-text", "keyword"),
        )
        self.assertEqual(
            self.invoke_cli("--tool", "read_file", "path=README.md"),
            "Equation demo\nkeyword line",
        )

    def test_tool_protocol_file_contract(self):
        tool_call_path = self.project_root / "tool-call.json"
        tool_call_path.write_text(
            json.dumps(
                {"name": "read_file", "arguments": {"path": "README.md"}},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        self.assertEqual(
            self.invoke_cli("--tool-call-file", "tool-call.json"),
            "Equation demo\nkeyword line",
        )

        tool_result = json.loads(
            self.invoke_cli("--tool-result-file", "tool-call.json")
        )
        self.assertEqual(tool_result["result"], "Equation demo\nkeyword line\n")

        history = json.loads(self.invoke_cli("--tool-history-file", "tool-call.json"))
        self.assertEqual(
            [message["role"] for message in history],
            ["user", "assistant", "tool"],
        )

        offline_history = json.loads(
            self.invoke_cli("--offline-agent-file", "tool-call.json")
        )
        self.assertEqual(offline_history[-1]["role"], "assistant")
        self.assertIn("离线模拟回答", offline_history[-1]["content"])

    def test_write_and_replace_cli_contract(self):
        write_output = self.invoke_cli(
            "--write-file",
            "notes/demo.txt",
            "alpha",
        )
        self.assertIn("写入成功", write_output)
        self.assertEqual(
            (self.project_root / "notes" / "demo.txt").read_text(encoding="utf-8"),
            "alpha",
        )

        replace_output = self.invoke_cli(
            "--replace-text",
            "notes/demo.txt",
            "alpha",
            "beta",
        )
        self.assertIn("替换成功", replace_output)
        self.assertEqual(
            (self.project_root / "notes" / "demo.txt").read_text(encoding="utf-8"),
            "beta",
        )
        self.assertEqual(
            (self.project_root / "notes" / "demo.txt.bak").read_text(encoding="utf-8"),
            "alpha",
        )

    def test_command_cli_preserves_argument_joining(self):
        with patch.object(
            tools, "run_command", return_value="command-ok"
        ) as run_command:
            output = self.invoke_cli("--run-command", "python", "--version")

        self.assertEqual(output, "command-ok")
        run_command.assert_called_once_with("python --version")

    def test_agent_cli_preserves_task_joining_without_network(self):
        cases = [
            ("--agent-chat", "run_agent_chat", "chat-ok"),
            ("--agent-chat-trace", "run_agent_chat_trace", "trace-ok"),
        ]
        for option, function_name, expected in cases:
            with self.subTest(option=option):
                with patch.object(
                    agent, function_name, return_value=expected
                ) as handler:
                    output = self.invoke_cli(option, "解释", "README")

                self.assertEqual(output, expected)
                handler.assert_called_once_with("解释 README")

    def test_failure_classification_and_offline_agent_contract(self):
        self.assertEqual(
            self.invoke_cli(
                "--classify-failure",
                "错误：HTTP",
                "503",
                "Service",
                "Unavailable",
            ),
            "retry",
        )

        result = json.loads(self.invoke_cli("--mini-agent", "README"))
        self.assertEqual(result["task"], "README")
        self.assertIn("Equation", result["final_answer"])
        self.assertGreaterEqual(len(result["steps"]), 2)


if __name__ == "__main__":
    unittest.main()
