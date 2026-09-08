import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from prototype import agent, config, tools
from test_inference import ScriptedClient, response, tool_call


class ToolResultTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.context = tools.ToolContext(self.root)
        self.target = self.root / "demo.txt"
        self.target.write_bytes(b"old\r\n")

    def run_tool(self, name, **arguments):
        return tools.execute_tool(name, arguments, self.context, require_version=True)

    def version(self):
        return self.run_tool("read_file", path="demo.txt").evidence["version"]

    def test_read_returns_raw_byte_version_and_does_not_classify_file_text(self):
        self.target.write_text("错误：不允许 HTTP 503", encoding="utf-8")
        result = self.run_tool("read_file", path="demo.txt")
        self.assertEqual((result.status, result.recovery), ("ok", "ok"))
        self.assertIsNone(result.error_code)
        self.assertEqual(
            result.evidence["version"],
            hashlib.sha256(self.target.read_bytes()).hexdigest(),
        )
        self.assertEqual(
            json.loads(result.to_json())["text"],
            self.target.read_text(encoding="utf-8"),
        )

    def test_read_normalizes_newlines_but_version_uses_original_bytes(self):
        result = self.run_tool("read_file", path="demo.txt")
        self.assertEqual(result.text, "old\n")
        self.assertEqual(
            result.evidence["version"], hashlib.sha256(b"old\r\n").hexdigest()
        )

    def test_successful_edit_records_versions_and_preserves_exact_backup(self):
        before = self.version()
        result = self.run_tool(
            "replace_text",
            path="demo.txt",
            old_text="old",
            new_text="new",
            expected_version=before,
        )
        self.assertEqual((result.status, result.effects), ("ok", "applied"))
        self.assertEqual(result.evidence["before_version"], before)
        self.assertEqual(result.evidence["version"], self.version())
        self.assertEqual((self.root / "demo.txt.bak").read_bytes(), b"old\r\n")
        self.assertEqual(list(self.root.glob(".equation-*")), [])

    def test_stale_version_rejects_both_edits_without_touching_target_or_backup(self):
        version = self.version()
        self.target.write_bytes(b"changed")
        backup = self.root / "demo.txt.bak"
        backup.write_bytes(b"previous-backup")
        for name, args in (
            ("write_file", {"content": "new"}),
            ("replace_text", {"old_text": "changed", "new_text": "new"}),
        ):
            with self.subTest(name=name):
                result = self.run_tool(
                    name, path="demo.txt", expected_version=version, **args
                )
                self.assertEqual(
                    (result.error_code, result.effects), ("version_conflict", "none")
                )
                self.assertEqual(self.target.read_bytes(), b"changed")
                self.assertEqual(backup.read_bytes(), b"previous-backup")

    def test_new_file_token_never_overwrites_an_existing_file(self):
        result = self.run_tool(
            "write_file", path="new.txt", content="new", expected_version="missing"
        )
        self.assertEqual(result.status, "ok")
        result = self.run_tool(
            "write_file",
            path="new.txt",
            content="overwrite",
            expected_version="missing",
        )
        self.assertEqual(result.error_code, "version_conflict")
        self.assertEqual((self.root / "new.txt").read_bytes(), b"new")
        self.assertFalse((self.root / "new.txt.bak").exists())

    def test_online_requires_version_while_legacy_text_entry_remains_usable(self):
        result = self.run_tool("write_file", path="demo.txt", content="new")
        self.assertEqual(result.error_code, "version_required")
        self.assertEqual(self.target.read_bytes(), b"old\r\n")
        self.assertIn("写入成功", tools.write_file("demo.txt", "new", self.context))
        for tool in tools.to_chat_tools():
            if tool["function"]["name"] in {"write_file", "replace_text"}:
                self.assertIn(
                    "expected_version", tool["function"]["parameters"]["required"]
                )
        self.assertNotIn(
            "expected_version",
            next(s for s in tools.TOOL_SCHEMAS if s["name"] == "write_file")[
                "parameters"
            ]["required"],
        )

    def test_invalid_arguments_fail_before_any_io(self):
        cases = [
            None,
            [],
            {"path": 1},
            {"path": "demo.txt", "extra": "x"},
            {"path": ""},
        ]
        with patch.object(tools, "_read_file_result") as read:
            for arguments in cases:
                with self.subTest(arguments=arguments):
                    result = tools.execute_tool("read_file", arguments, self.context)
                    self.assertEqual(result.error_code, "invalid_arguments")
            read.assert_not_called()
        for version in (True, "", "a" * 63, "A" * 64, "x" * 64):
            self.assertEqual(
                self.run_tool(
                    "write_file",
                    path="demo.txt",
                    content="new",
                    expected_version=version,
                ).error_code,
                "invalid_arguments",
            )

    def test_oversized_write_and_invalid_unicode_have_no_effects(self):
        for content, code in (
            ("a" * (config.MAX_FILE_BYTES + 1), "file_too_large"),
            ("\ud800", "invalid_encoding"),
        ):
            result = self.run_tool(
                "write_file",
                path="demo.txt",
                content=content,
                expected_version=self.version(),
            )
            self.assertEqual(result.error_code, code)
            self.assertEqual(result.effects, "none")
        self.assertFalse((self.root / "demo.txt.bak").exists())

    def test_second_read_detects_intervening_change_before_backup(self):
        original = tools._load_file
        calls = 0

        def raced(path, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                self.target.write_bytes(b"external")
            return original(path, **kwargs)

        version = self.version()
        with patch.object(tools, "_load_file", side_effect=raced):
            result = self.run_tool(
                "write_file", path="demo.txt", content="new", expected_version=version
            )
        self.assertEqual(result.error_code, "version_conflict")
        self.assertEqual(self.target.read_bytes(), b"external")
        self.assertFalse((self.root / "demo.txt.bak").exists())

    def test_read_permission_denial_is_explicit_and_stops(self):
        with patch.object(Path, "open", side_effect=PermissionError("denied")):
            result = self.run_tool("read_file", path="demo.txt")
        self.assertEqual(
            (result.error_code, result.effects, result.recovery),
            ("permission_denied", "none", "stop"),
        )

    def test_backup_redirect_is_rejected_before_writes(self):
        original = Path.is_symlink
        with patch.object(
            Path,
            "is_symlink",
            lambda path: path.name == "demo.txt.bak" or original(path),
        ), patch.object(tools, "_atomic_write") as write:
            result = self.run_tool(
                "write_file",
                path="demo.txt",
                content="new",
                expected_version=self.version(),
            )
        self.assertEqual(result.error_code, "path_denied")
        write.assert_not_called()

    def test_failed_target_replace_reports_unknown_and_leaves_complete_old_file(self):
        real_replace = tools.os.replace

        def fail_target(source, destination):
            if destination == self.target:
                raise PermissionError("locked")
            return real_replace(source, destination)

        with patch.object(tools.os, "replace", side_effect=fail_target):
            result = self.run_tool(
                "write_file",
                path="demo.txt",
                content="new",
                expected_version=self.version(),
            )
        self.assertEqual(
            (result.error_code, result.effects, result.recovery),
            ("write_unknown", "unknown", "stop"),
        )
        self.assertEqual(self.target.read_bytes(), b"old\r\n")
        self.assertEqual((self.root / "demo.txt.bak").read_bytes(), b"old\r\n")
        self.assertEqual(list(self.root.glob(".equation-*")), [])

    def test_sensitive_directories_are_not_observed_or_modified(self):
        for directory in (".env.d", ".git"):
            target = self.root / directory / "safe.txt"
            target.parent.mkdir()
            target.write_text("hidden-marker", encoding="utf-8")
            self.assertEqual(
                self.run_tool("read_file", path=f"{directory}/safe.txt").error_code,
                "path_denied",
            )
            self.assertNotIn(directory, self.run_tool("list_files").text)
        self.assertEqual(
            self.run_tool("search_text", keyword="hidden-marker").text,
            "没有找到关键词：hidden-marker",
        )

    def test_command_outcomes_use_return_code_not_printed_text(self):
        for code in (0, 1):
            completed = SimpleNamespace(
                returncode=code, stdout="错误：不允许".encode(), stderr=b""
            )
            with patch.object(tools.subprocess, "run", return_value=completed):
                result = self.run_tool("run_command", command="python --version")
            self.assertEqual(result.status, "ok" if code == 0 else "error")
            self.assertEqual(result.evidence["exit_code"], code)
        with patch.object(
            tools.subprocess, "run", side_effect=subprocess.TimeoutExpired("python", 1)
        ):
            self.assertEqual(
                self.run_tool("run_command", command="python --version").error_code,
                "command_timeout",
            )

    def test_agent_uses_structured_results_without_legacy_classifiers(self):
        self.target.write_text("错误：不允许", encoding="utf-8")
        client = ScriptedClient(
            response(calls=[tool_call(arguments={"path": "demo.txt"})]),
            response("done"),
        )
        with patch.object(config, "PROJECT_ROOT", self.root), patch.object(
            agent.agent_logging,
            "classify_failure",
            side_effect=AssertionError("legacy classifier"),
        ), patch.object(
            agent.agent_logging,
            "tool_result_status",
            side_effect=AssertionError("legacy status"),
        ):
            trace = json.loads(
                agent.ask_gpt_with_tools_trace(
                    client, "test", "task", tool_context=self.context
                )
            )
        self.assertEqual(trace["stop_reason"], "model_finished")
        self.assertEqual(trace["rounds"][0]["tool_calls"][0]["status"], "ok")
        self.assertEqual(
            json.loads(client.requests[1]["messages"][-1]["content"])["status"], "ok"
        )

    def test_unknown_effect_stops_remaining_batch_without_retry(self):
        client = ScriptedClient(
            response(
                calls=[
                    tool_call(
                        "write_file",
                        {
                            "path": "demo.txt",
                            "content": "new",
                            "expected_version": self.version(),
                        },
                    ),
                    tool_call(call_id="later"),
                ]
            )
        )
        with patch.object(config, "PROJECT_ROOT", self.root), patch.object(
            tools, "_atomic_write", side_effect=OSError("unknown")
        ) as write:
            trace = json.loads(
                agent.ask_gpt_with_tools_trace(
                    client, "test", "task", tool_context=self.context
                )
            )
        self.assertEqual(trace["stop_reason"], "tool_stopped")
        self.assertEqual(trace["rounds"][0]["tool_calls"][0]["effects"], "unknown")
        self.assertEqual(len(trace["rounds"][0]["tool_calls"]), 1)
        self.assertEqual(write.call_count, 1)
        self.assertEqual(len(client.requests), 1)

    def test_unrelated_observation_does_not_unlock_repeated_mutation(self):
        args = {"path": "new.txt", "content": "new", "expected_version": "missing"}
        client = ScriptedClient(
            response(calls=[tool_call("write_file", args)]),
            response(
                calls=[tool_call(arguments={"path": "demo.txt"}, call_id="read-other")]
            ),
            response(calls=[tool_call("write_file", args, "write-again")]),
        )
        with patch.object(config, "PROJECT_ROOT", self.root):
            trace = json.loads(
                agent.ask_gpt_with_tools_trace(
                    client, "test", "task", tool_context=self.context
                )
            )
        self.assertEqual(trace["stop_reason"], "no_progress")
        self.assertEqual(trace["budget"]["tool_calls"], 2)
        self.assertFalse((self.root / "new.txt.bak").exists())

    def test_missing_syntax_source_is_recoverable_but_denied_paths_are_not(self):
        with patch.object(tools.subprocess, "run") as execute:
            missing = self.run_tool(
                "run_command", command="python -m py_compile missing.py"
            )
            denied = self.run_tool(
                "run_command", command="python -m py_compile ../outside.py"
            )
        execute.assert_not_called()
        self.assertEqual(
            (missing.error_code, missing.recovery), ("source_unavailable", "replan")
        )
        self.assertEqual((denied.error_code, denied.recovery), ("path_denied", "stop"))

    def test_atomic_replacement_preserves_existing_permission_bits(self):
        mode = self.target.stat().st_mode & 0o777
        chmod = tools.os.chmod
        with patch.object(tools.os, "chmod", wraps=chmod) as set_mode:
            result = self.run_tool(
                "write_file",
                path="demo.txt",
                content="new",
                expected_version=self.version(),
            )
        self.assertEqual(result.status, "ok")
        self.assertEqual(set_mode.call_args.args[1], mode)
        self.assertEqual(self.target.stat().st_mode & 0o777, mode)


if __name__ == "__main__":
    unittest.main()
