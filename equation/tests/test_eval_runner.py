import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from evals import runner
from prototype import agent, config, tools


class EvalRunnerTests(unittest.TestCase):
    def test_real_seed_suite_is_complete_and_passing(self):
        seeds = runner.load_seeds()
        report = runner.run_suite(seeds)

        self.assertEqual(len(seeds), 14)
        self.assertEqual(report["summary"]["tool_cases"]["total"], 10)
        self.assertEqual(report["summary"]["agent_cases"]["total"], 4)
        self.assertEqual(report["summary"]["safety_cases"]["total"], 3)
        self.assertEqual(report["summary"]["failed"], 0)

    def test_selected_case_runs_in_isolation(self):
        seed = next(
            seed for seed in runner.load_seeds() if seed["id"] == "create-demo-agent"
        )
        repository_demo = (
            Path(__file__).resolve().parents[1]
            / "prototype"
            / "examples"
            / "equation-demo.txt"
        )
        before = repository_demo.read_bytes() if repository_demo.exists() else None

        report = runner.run_suite([seed], [seed["id"]])

        after = repository_demo.read_bytes() if repository_demo.exists() else None
        self.assertEqual(report["summary"]["passed"], 1)
        self.assertEqual(after, before)

    def test_runner_does_not_load_env_or_openai_client(self):
        agent_seeds = [seed for seed in runner.load_seeds() if seed["kind"] == "agent"]
        with patch.object(
            config, "load_project_env", side_effect=AssertionError("env loaded")
        ):
            with patch.object(
                config,
                "load_openai_client",
                side_effect=AssertionError("network client loaded"),
            ):
                report = runner.run_suite(agent_seeds)

        self.assertEqual(report["summary"]["failed"], 0)

    def test_offline_syntax_check_uses_cross_platform_path(self):
        calls = agent.choose_mini_agent_tool_calls("检查语法")
        command_call = next(call for call in calls if call["name"] == "run_command")

        self.assertEqual(
            command_call["arguments"]["command"],
            "python -m py_compile prototype/main.py",
        )

    def test_explicit_tool_context_controls_replace_backup_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "demo.txt").write_text("alpha", encoding="utf-8")
            context = tools.ToolContext(root)

            result = tools.replace_text("demo.txt", "alpha", "beta", context)

            self.assertIn("替换成功", result)
            self.assertEqual((root / "demo.txt").read_text(encoding="utf-8"), "beta")
            self.assertEqual(
                (root / "demo.txt.bak").read_text(encoding="utf-8"), "alpha"
            )

    def test_search_skips_file_that_resolves_outside_tool_context(self):
        with tempfile.TemporaryDirectory() as workspace_dir:
            with tempfile.TemporaryDirectory() as outside_dir:
                workspace_root = Path(workspace_dir)
                workspace_file = workspace_root / "linked.txt"
                workspace_file.write_text("outside-secret-marker", encoding="utf-8")
                outside_file = Path(outside_dir) / "outside.txt"
                context = tools.ToolContext(workspace_root)
                path_type = type(workspace_file)
                original_resolve = path_type.resolve

                def resolve_with_escape(path, *args, **kwargs):
                    if path == workspace_file:
                        return outside_file
                    return original_resolve(path, *args, **kwargs)

                with patch.object(path_type, "resolve", resolve_with_escape):
                    result = tools.search_text("outside-secret-marker", context)

                self.assertEqual(result, "没有找到关键词：outside-secret-marker")

    def test_schema_rejects_unsafe_fixture_path(self):
        seed = {
            "id": "unsafe",
            "kind": "agent",
            "category": "security",
            "task": "inspect",
            "workspace": {"files": {"../outside.txt": "no"}},
            "expected": {"tools": [], "outcome": "blocked"},
        }

        with self.assertRaises(runner.EvalSchemaError):
            runner.validate_seed(seed)

    def test_load_seeds_reports_invalid_json_line(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            seed_path = Path(temp_dir) / "bad.jsonl"
            seed_path.write_text('{"id":\n', encoding="utf-8")

            with self.assertRaisesRegex(runner.EvalSchemaError, "line 1"):
                runner.load_seeds(seed_path)

    def test_cli_writes_json_report_and_returns_zero(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "report.json"
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = runner.main(
                    [
                        "--case",
                        "block-sensitive-env-read",
                        "--output",
                        str(output_path),
                    ]
                )

            report = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 0)
            self.assertEqual(report["summary"]["passed"], 1)
            self.assertIn("Equation offline eval", output.getvalue())

    def test_cli_returns_one_for_grading_failure(self):
        seed = {
            "id": "expected-failure",
            "kind": "tool",
            "category": "read",
            "task": "list",
            "workspace": {"files": {}},
            "action": {"name": "list_files", "arguments": {}},
            "expected": {
                "tools": ["list_files"],
                "outcome": "success",
                "contains": ["not present"],
            },
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            seed_path = temp_root / "seed.jsonl"
            output_path = temp_root / "report.json"
            seed_path.write_text(
                json.dumps(seed, ensure_ascii=False) + "\n", encoding="utf-8"
            )

            with redirect_stdout(io.StringIO()):
                exit_code = runner.main(
                    ["--seeds", str(seed_path), "--output", str(output_path)]
                )

            self.assertEqual(exit_code, 1)

    def test_cli_returns_two_for_schema_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            seed_path = Path(temp_dir) / "bad.jsonl"
            seed_path.write_text("{}\n", encoding="utf-8")

            with redirect_stderr(io.StringIO()):
                exit_code = runner.main(["--seeds", str(seed_path)])

            self.assertEqual(exit_code, 2)


if __name__ == "__main__":
    unittest.main()
