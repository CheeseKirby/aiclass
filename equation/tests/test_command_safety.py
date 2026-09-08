"""Command contracts: no untrusted execution and no repository fixtures."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prototype import config, tools


class CommandSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name) / "project"
        self.root.mkdir()
        self.context = tools.ToolContext(self.root)
        self.source = self.root / "prototype" / "demo.py"
        self.source.parent.mkdir()
        self.source.write_text("VALUE = 1\n", encoding="utf-8")

    def run_command(self, command):
        return tools.run_command(command, self.context)

    def assert_rejected(self, commands):
        for command in commands:
            with self.subTest(command=command):
                with patch.object(
                    tools.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess([], 0, b"", b""),
                ) as execute:
                    result = self.run_command(command)
                self.assertTrue(result.startswith("错误："), result)
                execute.assert_not_called()

    def test_only_exact_python_aliases_are_accepted(self):
        self.assert_rejected(
            [
                "./python --version",
                "prototype/python --version",
                "/usr/bin/python --version",
                r"C:\tools\python.exe --version",
                r"\\host\share\python.exe --version",
                "python3 --version",
                "python.exe.bat --version",
                "python --version extra",
            ]
        )
        for name in ("python", "python.exe"):
            with self.subTest(name=name):
                self.assertIn("exit code：0", self.run_command(name + " --version"))

    def test_scripts_tests_and_git_are_denied_without_isolation(self):
        self.assert_rejected(
            [
                "python prototype/demo.py",
                "python -c print(1)",
                "python -m pytest",
                "pytest",
                "pytest -p arbitrary_plugin",
                "git diff",
                "git diff --output=outside",
                "git diff --no-index a b",
                "python -m pip install package",
                "python -m site",
            ]
        )

    def test_invalid_input_and_shell_syntax_never_reach_executor(self):
        self.assert_rejected(
            [
                None,
                42,
                [],
                "",
                "   ",
                "python --version\x00",
                "python --version\n",
                "python --version && whoami",
                "python --version;whoami",
                "python --version | whoami",
                "python --version > result",
                'python -m py_compile "unterminated',
            ]
        )

    def test_syntax_contract_rejects_options_and_multiple_files(self):
        self.assert_rejected(
            [
                "python -m py_compile",
                "python -m py_compile -",
                "python -m py_compile --help",
                "python -m py_compile --quiet prototype/demo.py",
                "python -m py_compile prototype/demo.py prototype/demo.py",
                "python -I -m py_compile prototype/demo.py",
            ]
        )

    def test_path_traversal_absolute_and_windows_special_paths_are_denied(self):
        outside = Path(self.temp_dir.name) / "outside.py"
        outside.write_text("VALUE = 2\n", encoding="utf-8")
        self.assert_rejected(
            [
                "python -m py_compile prototype/../../outside.py",
                r"python -m py_compile prototype\..\..\outside.py",
                'python -m py_compile "' + str(outside) + '"',
                "python -m py_compile /outside.py",
                r"python -m py_compile C:outside.py",
                r"python -m py_compile \\host\share\outside.py",
                "python -m py_compile prototype/demo.py:stream.py",
                "python -m py_compile prototype//demo.py",
                "python -m py_compile ./prototype/demo.py",
                "python -m py_compile NUL.py",
                "python -m py_compile prototype./demo.py",
                "python -m py_compile prototype/-option.py",
            ]
        )

    def test_sensitive_hidden_cache_non_python_and_missing_targets_are_denied(self):
        for filename in (
            ".env.py",
            "api.txt",
            "text.txt",
            ".git/demo.py",
            ".env/demo.py",
        ):
            p = self.root / filename
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("VALUE = 1\n", encoding="utf-8")
        self.assert_rejected(
            [
                "python -m py_compile .env.py",
                "python -m py_compile api.txt",
                "python -m py_compile text.txt",
                "python -m py_compile .git/demo.py",
                "python -m py_compile .env/demo.py",
                "python -m py_compile missing.py",
                "python -m py_compile prototype",
            ]
        )

    def test_source_size_limit_is_checked_before_execution(self):
        self.source.write_bytes(b"x" * (config.MAX_FILE_BYTES + 1))
        self.assert_rejected(["python -m py_compile prototype/demo.py"])

    def test_rejects_symlink_files_and_directories(self):
        outside = Path(self.temp_dir.name) / "external"
        outside.mkdir()
        (outside / "demo.py").write_text("VALUE = 1\n", encoding="utf-8")
        try:
            (self.root / "linked.py").symlink_to(outside / "demo.py")
            (self.root / "linked").symlink_to(outside, target_is_directory=True)
            (self.root / "internal.py").symlink_to(self.source)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        self.assert_rejected(
            [
                "python -m py_compile linked.py",
                "python -m py_compile linked/demo.py",
                "python -m py_compile internal.py",
            ]
        )

    def test_link_rejection_does_not_depend_on_platform_link_privileges(self):
        with patch.object(Path, "is_symlink", return_value=True):
            self.assert_rejected(["python -m py_compile prototype/demo.py"])

    def test_resolved_directory_redirect_is_denied(self):
        original = Path.resolve

        def redirected(path, *args, **kwargs):
            if path == self.source.parent:
                return Path(self.temp_dir.name) / "outside"
            return original(path, *args, **kwargs)

        with patch.object(Path, "resolve", redirected):
            self.assert_rejected(["python -m py_compile prototype/demo.py"])

    def test_path_and_read_errors_fail_closed(self):
        for method, error in (
            ("resolve", RuntimeError("link loop")),
            ("open", OSError("unreadable")),
        ):
            with self.subTest(method=method):
                with patch.object(Path, method, side_effect=error):
                    self.assert_rejected(["python -m py_compile prototype/demo.py"])

    def test_file_size_limit_allows_exact_boundary(self):
        self.source.write_bytes(b"#" + b"x" * (config.MAX_FILE_BYTES - 1))
        self.assertIn(
            "exit code：0", self.run_command("python -m py_compile prototype/demo.py")
        )

    def test_tool_dispatch_uses_the_same_command_policy(self):
        with patch.object(tools.subprocess, "run") as execute:
            result = tools.run_tool_call(
                {"name": "run_command", "arguments": {"command": "git diff"}},
                self.context,
            )
        self.assertIn("不允许", result)
        execute.assert_not_called()

    def test_explicit_context_does_not_use_global_root(self):
        with patch.object(config, "PROJECT_ROOT", Path(self.temp_dir.name) / "absent"):
            self.assertIn(
                "exit code：0",
                self.run_command("python -m py_compile prototype/demo.py"),
            )

    def test_compilation_accepts_spaces_unicode_and_windows_separators(self):
        source = self.source.parent / "示例 文件.py"
        source.write_text("VALUE = '中文'\n", encoding="utf-8-sig")
        for name in ('"prototype/示例 文件.py"', r'"prototype\示例 文件.py"'):
            with self.subTest(name=name):
                self.assertIn(
                    "exit code：0", self.run_command("python -m py_compile " + name)
                )
        self.assertFalse(list(self.root.rglob("__pycache__")))

    def test_compilation_neither_executes_nor_writes_bytecode(self):
        self.source.write_text(
            "raise RuntimeError('must not execute')\n", encoding="utf-8"
        )
        self.assertIn(
            "exit code：0", self.run_command("python -m py_compile prototype/demo.py")
        )
        self.assertFalse(list(self.root.rglob("*.pyc")))

    def test_workspace_modules_and_python_environment_cannot_hijack_check(self):
        for filename in ("py_compile.py", "sitecustomize.py", "usercustomize.py"):
            (self.root / filename).write_text(
                "raise RuntimeError('must not import')\n", encoding="utf-8"
            )
        with patch.dict(
            os.environ, {"PYTHONPATH": str(self.root), "PYTHONHOME": str(self.root)}
        ):
            result = self.run_command("python -m py_compile prototype/demo.py")
        self.assertIn("exit code：0", result)

    def test_executor_uses_pinned_interpreter_isolation_and_no_inherited_env(self):
        completed = subprocess.CompletedProcess([], 0, b"", b"")
        with patch.dict(os.environ, {"EQUATION_TEST_SECRET": "fixture-only"}):
            with patch.object(
                tools.subprocess, "run", return_value=completed
            ) as execute:
                self.run_command("python -m py_compile prototype/demo.py")
        args, kwargs = execute.call_args
        self.assertEqual(args[0][0], sys.executable)
        self.assertIn("-I", args[0])
        self.assertIn("-S", args[0])
        self.assertEqual(kwargs["env"], {})
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["timeout"], config.COMMAND_TIMEOUT_SECONDS)
        self.assertEqual(kwargs["input"], self.source.read_bytes())

    def test_syntax_failure_and_timeout_preserve_result_contract(self):
        self.source.write_text("def broken(\n", encoding="utf-8")
        result = self.run_command("python -m py_compile prototype/demo.py")
        self.assertIn("exit code：1", result)
        self.assertIn("SyntaxError", result)
        with patch.object(
            tools.subprocess, "run", side_effect=subprocess.TimeoutExpired("python", 10)
        ):
            self.assertIn("命令超时", self.run_command("python --version"))
        with patch.object(
            tools.subprocess, "run", side_effect=OSError("fixture failure")
        ):
            self.assertIn("运行命令失败", self.run_command("python --version"))


if __name__ == "__main__":
    unittest.main()
