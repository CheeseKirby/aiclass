"""Deterministic profile, budget and shared-loop contracts; no live model calls."""

import copy
import json
import os
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from prototype import agent, config, inference, tools


def response(content="done", calls=(), usage=None, finish_reason="stop"):
    return NS(
        choices=[
            NS(
                message=NS(content=content, tool_calls=list(calls)),
                finish_reason=finish_reason,
            )
        ],
        usage=usage,
    )


def tool_call(name="read_file", arguments=None, call_id="call-1"):
    return NS(
        id=call_id,
        type="function",
        function=NS(
            name=name,
            arguments=json.dumps(
                arguments if arguments is not None else {"path": "README.md"}
            ),
        ),
    )


class ScriptedClient:
    def __init__(self, *outcomes):
        self.outcomes = iter(outcomes)
        self.requests = []
        self.options = []
        self.chat = NS(completions=self)

    def with_options(self, **options):
        self.options.append(options)
        return self

    def create(self, **kwargs):
        self.requests.append(copy.deepcopy(kwargs))
        outcome = next(self.outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome(kwargs) if callable(outcome) else outcome


class Clock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class InferenceConfigTests(unittest.TestCase):
    def test_default_and_explicit_profile_selection(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(config.get_inference_profile().name, "balanced")
        for name in ("fast", "balanced", "deep"):
            with patch.dict(os.environ, {"EQUATION_INFERENCE_PROFILE": name}):
                self.assertEqual(config.get_inference_profile().name, name)
                self.assertEqual(config.get_inference_profile("fast").name, "fast")

    def test_invalid_profile_is_rejected_before_model_request(self):
        for name in ("", "FAST", "unknown", 1, []):
            with self.subTest(name=name):
                client = ScriptedClient()
                with self.assertRaises(ValueError):
                    agent.ask_gpt_with_tools(client, "test", "task", profile=name)
                self.assertFalse(client.requests)

    def test_limits_reject_nonpositive_nonfinite_and_wrong_types(self):
        for field in (
            "max_model_calls",
            "max_tool_calls",
            "max_context_chars",
            "max_output_chars",
        ):
            for value in (0, -1, 1.5, True, "1", float("nan"), float("inf")):
                with self.subTest(field=field, value=value), self.assertRaises(
                    ValueError
                ):
                    config.BudgetLimits(**{field: value})
        for value in (0, -1, True, "1", float("nan"), float("inf"), -float("inf")):
            with self.subTest(seconds=value), self.assertRaises(ValueError):
                config.BudgetLimits(max_seconds=value)

    def test_profile_limits_are_immutable_and_shared_defaults_do_not_accumulate(self):
        limits = config.get_inference_profile().limits
        with self.assertRaises(FrozenInstanceError):
            limits.max_model_calls = 1
        first = inference.RunBudget(limits)
        first.before_model()
        self.assertEqual(inference.RunBudget(limits).model_calls, 0)

    def test_invalid_max_steps_and_limits_are_rejected(self):
        for steps in (0, -1, True, 1.5):
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                agent.ask_gpt_with_tools(
                    ScriptedClient(), "test", "task", max_steps=steps
                )
        with self.assertRaises(ValueError):
            agent.ask_gpt_with_tools(ScriptedClient(), "test", "task", limits={})


class InferenceLoopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.context = tools.ToolContext(self.root)
        (self.root / "README.md").write_text("fixture", encoding="utf-8")
        root_patch = patch.object(config, "PROJECT_ROOT", self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)
        env_patch = patch.dict(os.environ, {"EQUATION_INFERENCE_PROFILE": "balanced"})
        env_patch.start()
        self.addCleanup(env_patch.stop)
        self.clock = Clock()

    def trace(self, client, **options):
        return json.loads(
            agent.ask_gpt_with_tools_trace(
                client,
                "test",
                "task",
                clock=self.clock,
                tool_context=self.context,
                **options
            )
        )

    def test_direct_answer_and_trace_have_same_requests_and_do_not_claim_verification(
        self,
    ):
        plain = ScriptedClient(response("hello"))
        detailed = ScriptedClient(response("hello"))
        answer = agent.ask_gpt_with_tools(plain, "test", "task", clock=self.clock)
        self.assertFalse((self.root / "logs").exists())
        trace = self.trace(detailed)
        self.assertEqual(answer, trace["final_answer"])
        self.assertEqual(plain.requests, detailed.requests)
        self.assertEqual(trace["stop_reason"], "model_finished")
        self.assertEqual(trace["status"], "unverified")
        self.assertEqual(trace["verification_status"], "not_evaluated")
        self.assertEqual(trace["budget"]["model_calls"], 1)
        self.assertEqual(
            trace["model_settings"], {"requested": {}, "sent": {}, "effective": None}
        )

    def test_modes_send_distinct_strategy_but_identical_tools(self):
        schemas = []
        strategies = []
        for mode in ("fast", "balanced", "deep"):
            client = ScriptedClient(response())
            trace = self.trace(client, profile=mode)
            schemas.append(client.requests[0]["tools"])
            strategies.append(client.requests[0]["messages"][0]["content"])
            self.assertEqual(trace["inference_profile"], mode)
            self.assertIn("未验证不得", strategies[-1])
            self.assertNotIn("reasoning_effort", client.requests[0])
        self.assertEqual(schemas[0], schemas[1])
        self.assertEqual(schemas[1], schemas[2])
        self.assertEqual(len(set(strategies)), 3)
        self.assertIn("不得省略必要验证", strategies[0])
        self.assertIn("简短计划", strategies[1])
        self.assertIn("比较关键方案", strategies[2])

    def test_plan_observe_and_final_answer_keep_message_pairing_in_both_entries(self):
        scripts = [
            response("计划：先读说明。", [tool_call()], finish_reason="tool_calls"),
            response("已读取说明，尚未修改。"),
        ]
        plain = ScriptedClient(*scripts)
        detailed = ScriptedClient(*scripts)
        answer = agent.ask_gpt_with_tools(
            plain, "test", "task", clock=self.clock, tool_context=self.context
        )
        trace = self.trace(detailed)
        self.assertEqual(answer, trace["final_answer"])
        self.assertEqual(plain.requests, detailed.requests)
        messages = detailed.requests[1]["messages"]
        self.assertEqual(
            messages[-1],
            {
                "role": "tool",
                "tool_call_id": "call-1",
                "content": tools.execute_tool(
                    "read_file", {"path": "README.md"}, self.context
                ).to_json(),
            },
        )
        self.assertEqual(messages[-2]["tool_calls"][0]["id"], "call-1")

    def test_failure_can_be_corrected_using_actual_tool_evidence(self):
        def correction(request):
            self.assertIn("文件不存在", request["messages"][-1]["content"])
            return response("改读存在的说明", [tool_call(call_id="call-2")])

        client = ScriptedClient(
            response("先读文件", [tool_call(arguments={"path": "missing.txt"})]),
            correction,
            response("done"),
        )
        trace = self.trace(client)
        self.assertEqual(trace["rounds"][0]["tool_calls"][0]["recovery"], "replan")
        self.assertEqual(
            trace["rounds"][1]["tool_calls"][0]["result_preview"], "fixture"
        )
        self.assertEqual(trace["stop_reason"], "model_finished")

    def test_identical_observations_stop_without_a_third_request(self):
        client = ScriptedClient(
            response("read", [tool_call()]),
            response("read again", [tool_call(call_id="call-2")]),
        )
        trace = self.trace(client)
        self.assertEqual(trace["stop_reason"], "no_progress")
        self.assertEqual(trace["budget"]["model_calls"], 2)

    def test_changed_observation_is_not_mistaken_for_no_progress(self):
        client = ScriptedClient(
            response("read", [tool_call()]),
            response("read", [tool_call(call_id="call-2")]),
            response(),
        )
        with patch.object(
            tools,
            "execute_tool",
            side_effect=[tools.ToolResult("old"), tools.ToolResult("new")],
        ):
            self.assertEqual(self.trace(client)["stop_reason"], "model_finished")

    def test_repeated_mutation_without_observation_is_not_executed_twice(self):
        args = {"path": "demo.txt", "content": "fixture"}
        client = ScriptedClient(
            response("write", [tool_call("write_file", args)]),
            response("write again", [tool_call("write_file", args, "call-2")]),
        )
        with patch.object(
            tools, "execute_tool", return_value=tools.ToolResult("写入完成")
        ) as dispatch:
            trace = self.trace(client)
        dispatch.assert_called_once()
        self.assertEqual(trace["stop_reason"], "no_progress")

    def test_unknown_mutation_result_is_never_retried(self):
        client = ScriptedClient(
            response(
                "write",
                [tool_call("write_file", {"path": "demo.txt", "content": "fixture"})],
            )
        )
        with patch.object(
            tools, "execute_tool", side_effect=RuntimeError("HTTP 503 result unknown")
        ) as dispatch:
            with self.assertRaises(RuntimeError):
                self.trace(client)
        dispatch.assert_called_once()
        self.assertEqual(len(client.requests), 1)

    def test_all_modes_retain_command_denial_and_stop(self):
        for mode in ("fast", "balanced", "deep"):
            with self.subTest(mode=mode), patch.object(
                tools.subprocess, "run"
            ) as execute:
                client = ScriptedClient(
                    response("run", [tool_call("run_command", {"command": "git diff"})])
                )
                trace = self.trace(client, profile=mode)
                self.assertEqual(trace["stop_reason"], "tool_stopped")
                self.assertIn("不允许", trace["final_answer"])
                execute.assert_not_called()

    def test_model_retries_share_call_budget_and_do_not_sleep_after_exhaustion(self):
        client = ScriptedClient(RuntimeError("HTTP 503"), RuntimeError("HTTP 503"))
        with patch.object(agent.time, "sleep") as sleep:
            trace = self.trace(client, limits=config.BudgetLimits(max_model_calls=2))
        self.assertEqual(trace["stop_reason"], "model_call_budget")
        self.assertEqual(len(client.requests), 2)
        self.assertEqual(trace["budget"]["model_calls"], 2)
        sleep.assert_called_once_with(1)
        self.assertEqual(client.options, [{"max_retries": 0}])

    def test_retry_success_with_missing_failed_usage_is_not_reported_as_total(self):
        usage = NS(prompt_tokens=10, completion_tokens=5, total_tokens=15)
        client = ScriptedClient(RuntimeError("HTTP 503"), response(usage=usage))
        with patch.object(agent.time, "sleep"):
            trace = self.trace(client)
        self.assertFalse(trace["budget"]["usage_complete"])
        self.assertIsNone(trace["budget"]["usage"]["total_tokens"])
        self.assertEqual(trace["budget"]["reported_usage"]["total_tokens"], 15)

    def test_model_budget_stops_after_returned_tools_without_an_extra_request(self):
        client = ScriptedClient(response("read", [tool_call()]))
        trace = self.trace(client, limits=config.BudgetLimits(max_model_calls=1))
        self.assertEqual(trace["stop_reason"], "model_call_budget")
        self.assertEqual(trace["budget"]["tool_calls"], 1)

    def test_tool_budget_stops_mid_batch_without_dispatching_remainder(self):
        client = ScriptedClient(
            response("read twice", [tool_call(), tool_call(call_id="call-2")])
        )
        with patch.object(
            tools, "execute_tool", return_value=tools.ToolResult("fixture")
        ) as dispatch:
            trace = self.trace(client, limits=config.BudgetLimits(max_tool_calls=1))
        self.assertEqual(trace["stop_reason"], "tool_call_budget")
        dispatch.assert_called_once()
        self.assertEqual(len(trace["rounds"][0]["tool_calls"]), 1)

    def test_time_exhaustion_after_response_prevents_tool_execution(self):
        def slow_response(_request):
            self.clock.advance(10)
            return response("read", [tool_call()])

        client = ScriptedClient(slow_response)
        with patch.object(tools, "execute_tool") as dispatch:
            trace = self.trace(client, limits=config.BudgetLimits(max_seconds=10))
        dispatch.assert_not_called()
        self.assertEqual(trace["stop_reason"], "time_budget")
        self.assertEqual(client.requests[0]["timeout"], 10)

    def test_retry_delay_that_cannot_fit_does_not_sleep_or_retry(self):
        client = ScriptedClient(RuntimeError("HTTP 503"))
        with patch.object(agent.time, "sleep") as sleep:
            trace = self.trace(client, limits=config.BudgetLimits(max_seconds=1))
        sleep.assert_not_called()
        self.assertEqual(trace["stop_reason"], "time_budget")
        self.assertEqual(len(client.requests), 1)

    def test_retry_rechecks_clock_after_sleep(self):
        client = ScriptedClient(RuntimeError("HTTP 503"))
        with patch.object(
            agent.time, "sleep", side_effect=lambda _seconds: self.clock.advance(10)
        ):
            trace = self.trace(client, limits=config.BudgetLimits(max_seconds=5))
        self.assertEqual(trace["stop_reason"], "time_budget")
        self.assertEqual(len(client.requests), 1)

    def test_time_exhaustion_after_tool_stops_before_next_action(self):
        def slow_tool(*_args, **_kwargs):
            self.clock.advance(10)
            return tools.ToolResult("fixture")

        client = ScriptedClient(
            response("read", [tool_call(), tool_call(call_id="call-2")])
        )
        with patch.object(tools, "execute_tool", side_effect=slow_tool) as dispatch:
            trace = self.trace(client, limits=config.BudgetLimits(max_seconds=10))
        dispatch.assert_called_once()
        self.assertEqual(trace["stop_reason"], "time_budget")
        self.assertEqual(len(trace["rounds"][0]["tool_calls"]), 1)

    def test_context_overflow_fails_closed_without_model_request(self):
        client = ScriptedClient()
        trace = self.trace(client, limits=config.BudgetLimits(max_context_chars=1))
        self.assertEqual(trace["stop_reason"], "context_budget")
        self.assertFalse(client.requests)
        self.assertIsNone(trace["model_settings"]["sent"])

    def test_output_budget_counts_arguments_and_stops_before_side_effects(self):
        client = ScriptedClient(
            response(
                "", [tool_call("write_file", {"path": "demo.txt", "content": "x" * 40})]
            )
        )
        with patch.object(tools, "execute_tool") as dispatch:
            trace = self.trace(client, limits=config.BudgetLimits(max_output_chars=20))
        dispatch.assert_not_called()
        self.assertEqual(trace["stop_reason"], "output_budget")
        self.assertGreater(trace["budget"]["output_chars"], 20)

    def test_output_at_exact_boundary_can_be_returned(self):
        trace = self.trace(
            ScriptedClient(response("12345")),
            limits=config.BudgetLimits(max_output_chars=5),
        )
        self.assertEqual(
            trace["final_answer"],
            "12345\n未配置独立验收，以上为模型答复，任务尚未验收。",
        )
        self.assertEqual(trace["stop_reason"], "model_finished")

    def test_output_budget_accumulates_over_responses(self):
        first = response("", [tool_call()])
        call = first.choices[0].message.tool_calls[0]
        count = (
            len(call.id)
            + len(call.type)
            + len(call.function.name)
            + len(call.function.arguments)
        )
        client = ScriptedClient(first, response("12345"))
        trace = self.trace(
            client, limits=config.BudgetLimits(max_output_chars=count + 4)
        )
        self.assertEqual(trace["stop_reason"], "output_budget")
        self.assertEqual(trace["budget"]["output_chars"], count + 5)

    def test_complete_usage_is_summed_and_missing_usage_is_unknown(self):
        usage = NS(prompt_tokens=10, completion_tokens=5, total_tokens=15)
        client = ScriptedClient(
            response("read", [tool_call()], usage=usage), response(usage=usage)
        )
        trace = self.trace(client)
        self.assertTrue(trace["budget"]["usage_complete"])
        self.assertEqual(trace["budget"]["usage"]["total_tokens"], 30)
        unknown = self.trace(ScriptedClient(response()))
        self.assertFalse(unknown["budget"]["usage_complete"])
        self.assertIsNone(unknown["budget"]["usage"]["total_tokens"])

    def test_cancellation_prevents_initial_request(self):
        client = ScriptedClient()
        trace = self.trace(client, cancelled=lambda: True)
        self.assertEqual(trace["status"], "cancelled")
        self.assertFalse(client.requests)

    def test_cancellation_between_tools_preserves_completed_result(self):
        stopped = False

        def dispatch(*_args, **_kwargs):
            nonlocal stopped
            stopped = True
            return tools.ToolResult("fixture")

        client = ScriptedClient(
            response("read", [tool_call(), tool_call(call_id="call-2")])
        )
        with patch.object(tools, "execute_tool", side_effect=dispatch) as execute:
            trace = self.trace(client, cancelled=lambda: stopped)
        self.assertEqual(trace["status"], "cancelled")
        self.assertEqual(len(trace["rounds"][0]["tool_calls"]), 1)
        execute.assert_called_once()

    def test_truncated_or_refused_response_never_dispatches_tools(self):
        for reason in ("length", "content_filter", "refusal"):
            item = response("partial", [tool_call()], finish_reason=reason)
            if reason == "refusal":
                item.choices[0].message.refusal = "refused"
            with self.subTest(reason=reason), patch.object(
                tools, "execute_tool"
            ) as dispatch:
                trace = self.trace(ScriptedClient(item))
                self.assertEqual(trace["stop_reason"], "incomplete_response")
                dispatch.assert_not_called()

    def test_malformed_arguments_are_returned_as_error_not_empty_arguments(self):
        for raw in ("{broken", "[]", "null", "1", ""):
            call = tool_call("list_files", {})
            call.function.arguments = raw
            client = ScriptedClient(response("call", [call]), response())
            with self.subTest(raw=raw), patch.object(tools, "execute_tool") as dispatch:
                trace = self.trace(client)
                dispatch.assert_not_called()
                self.assertEqual(
                    trace["rounds"][0]["tool_calls"][0]["recovery"], "replan"
                )
                self.assertIn(
                    "有效 JSON 对象", client.requests[1]["messages"][-1]["content"]
                )

    def test_duplicate_call_ids_reject_entire_batch_before_dispatch(self):
        client = ScriptedClient(response("read", [tool_call(), tool_call()]))
        with patch.object(tools, "execute_tool") as dispatch:
            with self.assertRaises(ValueError):
                self.trace(client)
        dispatch.assert_not_called()

    def test_oversized_tool_envelope_counts_toward_output_budget(self):
        call = tool_call(call_id="x" * 100)
        client = ScriptedClient(response("", [call]))
        with patch.object(tools, "execute_tool") as dispatch:
            trace = self.trace(client, limits=config.BudgetLimits(max_output_chars=90))
        dispatch.assert_not_called()
        self.assertEqual(trace["stop_reason"], "output_budget")

    def test_same_actions_with_changed_argument_order_still_stop(self):
        first = tool_call("search_text", {"keyword": "x", "path": "README.md"})
        second = tool_call(
            "search_text", {"path": "README.md", "keyword": "x"}, "call-2"
        )
        client = ScriptedClient(
            response("search", [first]), response("search", [second])
        )
        with patch.object(tools, "execute_tool", return_value=tools.ToolResult("same")):
            self.assertEqual(self.trace(client)["stop_reason"], "no_progress")

    def test_compaction_overflow_does_not_send_an_oversized_second_request(self):
        client = ScriptedClient(response("read", [tool_call()]))
        real_compact = agent.context.compact_agent_messages

        def compact(messages, **kwargs):
            if len(messages) <= 2:
                return real_compact(messages, **kwargs)
            return messages, {"compressed": False, "over_budget": True}

        with patch.object(agent.context, "compact_agent_messages", side_effect=compact):
            trace = self.trace(client)
        self.assertEqual(trace["stop_reason"], "context_budget")
        self.assertEqual(len(client.requests), 1)

    def test_context_budget_keeps_task_and_mode_constraints(self):
        client = ScriptedClient(response("read", [tool_call()]), response())
        with patch.object(
            tools, "execute_tool", return_value=tools.ToolResult("R" * 5000)
        ):
            trace = self.trace(
                client, limits=config.BudgetLimits(max_context_chars=1200)
            )
        self.assertEqual(trace["stop_reason"], "model_finished")
        self.assertEqual(
            client.requests[0]["messages"][:2], client.requests[1]["messages"][:2]
        )
        self.assertLessEqual(
            agent.context.messages_char_count(client.requests[1]["messages"]), 1200
        )

    def test_model_capabilities_require_explicit_support(self):
        client = ScriptedClient()
        with self.assertRaises(ValueError):
            inference.ChatModelAdapter(client, "test", reasoning_effort="high")
        with self.assertRaises(ValueError):
            inference.ChatModelAdapter(client, "test", max_completion_tokens=100)
        for value in (0, -1, True, "100"):
            with self.assertRaises(ValueError):
                inference.ChatModelAdapter(
                    client,
                    "test",
                    max_completion_tokens=value,
                    supports_output_limit=True,
                )
        self.assertFalse(client.requests)

    def test_requested_sent_and_effective_model_settings_are_distinct(self):
        client = ScriptedClient(response())
        adapter = inference.ChatModelAdapter(
            client,
            "test",
            reasoning_effort="high",
            supported_reasoning_efforts=("high",),
            max_completion_tokens=100,
            supports_output_limit=True,
        )
        self.assertIsNone(adapter.describe_settings()["sent"])
        trace = self.trace(client, model_adapter=adapter)
        self.assertEqual(
            trace["model_settings"]["requested"],
            {"reasoning_effort": "high", "max_completion_tokens": 100},
        )
        self.assertEqual(
            trace["model_settings"]["sent"], trace["model_settings"]["requested"]
        )
        self.assertIsNone(trace["model_settings"]["effective"])
        self.assertEqual(client.requests[0]["reasoning_effort"], "high")
        self.assertEqual(client.requests[0]["max_completion_tokens"], 100)


if __name__ == "__main__":
    unittest.main()
