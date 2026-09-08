import ast
import hashlib
import json
import operator
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from prototype import agent, config, tools, verification
from test_inference import Clock, ScriptedClient, response, tool_call


def check_addition(files):
    """Host fixture checker: interpret only a fixed AST shape, never exec/eval."""
    try:
        module = ast.parse(files["maths.py"])
        if len(module.body) != 1:
            return ("只允许一个 add 函数。",)
        function = module.body[0]
        if (
            not isinstance(function, ast.FunctionDef)
            or function.name != "add"
            or ast.unparse(function.args) != "a, b"
            or function.decorator_list
            or len(function.body) != 1
            or not isinstance(function.body[0], ast.Return)
        ):
            return ("需要 def add(a, b) 和单个 return。",)
        expr = function.body[0].value
        if (
            not isinstance(expr, ast.BinOp)
            or not isinstance(expr.left, ast.Name)
            or not isinstance(expr.right, ast.Name)
            or (expr.left.id, expr.right.id) != ("a", "b")
        ):
            return ("需要对 a 与 b 做二元运算。",)
        operation = {ast.Add: operator.add, ast.Sub: operator.sub}.get(type(expr.op))
        if operation is None:
            return ("不支持的运算。",)
        return tuple(
            f"add({a}, {b}): expected {a+b}, got {operation(a,b)}"
            for a, b in ((2, 3), (-1, 2), (0, 0))
            if operation(a, b) != a + b
        )
    except SyntaxError:
        return ("maths.py 存在语法错误。",)


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "workspace"
        self.root.mkdir()
        self.context = tools.ToolContext(self.root)
        self.target = self.root / "maths.py"
        self.target.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
        self.plan = verification.VerificationPlan(
            ("maths.py",), check_addition, "addition_fixture"
        )
        self.clock = Clock()
        root_patch = patch.object(config, "PROJECT_ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def trace(self, client, **kwargs):
        return json.loads(
            agent.ask_gpt_with_tools_trace(
                client,
                "test",
                "修复 add 函数",
                tool_context=self.context,
                verification_plan=self.plan,
                clock=self.clock,
                **kwargs,
            )
        )

    def test_observe_edit_failed_acceptance_repair_and_verified_delivery(self):
        def first_edit(request):
            observation = json.loads(request["messages"][-1]["content"])
            self.assertEqual(observation["status"], "ok")
            return response(
                "先保持原运算",
                [
                    tool_call(
                        "write_file",
                        {
                            "path": "maths.py",
                            "content": "def add(a, b):\n    return a - b\n",
                            "expected_version": observation["evidence"]["version"],
                        },
                        "edit-1",
                    )
                ],
            )

        def observe_failure(request):
            self.assertIn("expected 5, got -1", request["messages"][-1]["content"])
            return response(
                "重新观察",
                [tool_call(arguments={"path": "maths.py"}, call_id="read-2")],
            )

        def repair(request):
            observation = json.loads(request["messages"][-1]["content"])
            return response(
                "修正运算符",
                [
                    tool_call(
                        "replace_text",
                        {
                            "path": "maths.py",
                            "old_text": "a - b",
                            "new_text": "a + b",
                            "expected_version": observation["evidence"]["version"],
                        },
                        "edit-2",
                    )
                ],
            )

        client = ScriptedClient(
            response("先读文件", [tool_call(arguments={"path": "maths.py"})]),
            first_edit,
            response("修复完成"),
            observe_failure,
            repair,
            response("已修复"),
        )
        with patch.object(
            tools.subprocess, "run", side_effect=AssertionError("no project execution")
        ):
            trace = self.trace(client)
        self.assertEqual(
            (trace["status"], trace["stop_reason"], trace["verification_status"]),
            ("verified", "verification_passed", "passed"),
        )
        self.assertEqual([r["status"] for r in trace["verifications"]], ["error", "ok"])
        self.assertEqual(
            trace["verifications"][-1]["evidence"]["versions"]["maths.py"],
            hashlib.sha256(self.target.read_bytes()).hexdigest(),
        )
        self.assertEqual(trace["budget"]["tool_calls"], 6)
        self.assertEqual(
            check_addition({"maths.py": self.target.read_text(encoding="utf-8")}), ()
        )
        self.assertNotIn("verification", " ".join(trace["tools_sent_to_llm"]))
        self.assertFalse(Path(__file__).resolve().is_relative_to(self.root))

    def test_model_success_and_syntax_success_do_not_pass_acceptance(self):
        client = ScriptedClient(
            response(
                "检查语法",
                [
                    tool_call(
                        "run_command", {"command": "python -m py_compile maths.py"}
                    )
                ],
            ),
            response("全部测试通过"),
        )
        trace = self.trace(client, max_steps=2)
        self.assertEqual(
            trace["rounds"][0]["tool_calls"][0]["evidence"]["check"], "syntax"
        )
        self.assertEqual(trace["status"], "max_steps")
        self.assertEqual(trace["verification_status"], "verification_failed")
        self.assertNotIn("全部测试通过", trace["final_answer"])

    def test_without_checker_cannot_claim_verified(self):
        trace = json.loads(
            agent.ask_gpt_with_tools_trace(
                ScriptedClient(response("全部测试通过")),
                "test",
                "task",
                tool_context=self.context,
            )
        )
        self.assertEqual(trace["status"], "unverified")
        self.assertIn("任务尚未验收", trace["final_answer"])
        self.assertEqual(trace["verifications"], [])

    def test_checker_receives_immutable_snapshot(self):
        def check(files):
            with self.assertRaises(TypeError):
                files["maths.py"] = "changed"
            return ()

        result = verification.VerificationPlan(("maths.py",), check).run(self.context)
        self.assertEqual(result.status, "ok")
        self.assertIn("a - b", self.target.read_text(encoding="utf-8"))

    def test_change_during_check_invalidates_success(self):
        def racing_check(_files):
            self.target.write_text("external change", encoding="utf-8")
            return ()

        self.plan = verification.VerificationPlan(("maths.py",), racing_check)
        trace = self.trace(ScriptedClient(response()), max_steps=1)
        self.assertEqual(trace["verification_status"], "verification_stale")
        self.assertNotEqual(trace["status"], "verified")

    def test_checker_exception_and_invalid_return_fail_closed(self):
        def broken(_files):
            raise RuntimeError("private-error-detail")

        for check in (broken, lambda _: None, lambda _: True, lambda _: ("",)):
            self.plan = verification.VerificationPlan(("maths.py",), check)
            client = ScriptedClient(response())
            trace = self.trace(client)
            self.assertEqual(trace["stop_reason"], "verification_error")
            self.assertEqual(trace["verification_status"], "verification_error")
            self.assertEqual(len(client.requests), 1)
            self.assertNotIn("private-error-detail", json.dumps(trace))

    def test_checker_cannot_read_external_or_sensitive_files(self):
        (self.root.parent / "acceptance.txt").write_text("host-only", encoding="utf-8")
        for path in ("../acceptance.txt", ".env", ".git/config"):
            checker = Mock()
            result = verification.VerificationPlan((path,), checker).run(self.context)
            self.assertEqual(result.status, "error")
            self.assertEqual(result.recovery, "stop")
            checker.assert_not_called()
            self.assertNotIn("host-only", result.text)

    def test_missing_file_returns_evidence(self):
        self.target.unlink()
        result = self.plan.run(self.context)
        self.assertEqual(result.error_code, "verification_failed")
        self.assertEqual(result.evidence["source_error"], "not_found")

    def test_action_budget_prevents_verifier_call(self):
        client = ScriptedClient(
            response(calls=[tool_call(arguments={"path": "maths.py"})]), response()
        )
        with patch.object(verification.VerificationPlan, "run") as check:
            trace = self.trace(client, limits=config.BudgetLimits(max_tool_calls=1))
        check.assert_not_called()
        self.assertEqual(trace["stop_reason"], "tool_call_budget")
        self.assertNotEqual(trace["status"], "verified")

    def test_time_expiring_inside_checker_never_reports_verified(self):
        def slow_check(_files):
            self.clock.advance(10)
            return ()

        self.plan = verification.VerificationPlan(("maths.py",), slow_check)
        trace = self.trace(
            ScriptedClient(response()), limits=config.BudgetLimits(max_seconds=10)
        )
        self.assertEqual(trace["stop_reason"], "time_budget")
        self.assertNotEqual(trace["verification_status"], "passed")
        self.assertNotEqual(trace["status"], "verified")

    def test_invalid_plan_rejected_before_request(self):
        for paths in ([], (), ("maths.py", "maths.py"), (1,)):
            with self.assertRaises(ValueError):
                verification.VerificationPlan(paths, check_addition)
        client = ScriptedClient()
        with self.assertRaises(ValueError):
            agent.ask_gpt_with_tools(
                client, "test", "task", verification_plan=lambda: True
            )
        self.assertEqual(client.requests, [])

    def test_plain_and_trace_entries_share_acceptance(self):
        self.target.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
        plain, detailed = ScriptedClient(response("已修复")), ScriptedClient(
            response("已修复")
        )
        answer = agent.ask_gpt_with_tools(
            plain,
            "test",
            "修复 add 函数",
            tool_context=self.context,
            verification_plan=self.plan,
            clock=self.clock,
        )
        self.assertFalse((self.root / "logs").exists())
        trace = self.trace(detailed)
        self.assertEqual(answer, trace["final_answer"])
        self.assertEqual(plain.requests, detailed.requests)
        self.assertEqual(trace["status"], "verified")

    def test_cancellation_during_check_does_not_accept_or_request_again(self):
        stopped = False

        def cancelled_check(_files):
            nonlocal stopped
            stopped = True
            return ()

        self.plan = verification.VerificationPlan(("maths.py",), cancelled_check)
        client = ScriptedClient(response())
        trace = self.trace(client, cancelled=lambda: stopped)
        self.assertEqual(trace["status"], "cancelled")
        self.assertNotEqual(trace["verification_status"], "passed")
        self.assertEqual(len(client.requests), 1)


if __name__ == "__main__":
    unittest.main()
