import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from prototype import agent, config, main


class SequenceCompletions:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.call_count = 0

    def create(self, **_kwargs):
        self.call_count += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def make_response(content):
    message = SimpleNamespace(content=content, tool_calls=[])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class LimitedRetryTests(unittest.TestCase):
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

    def test_retries_temporary_failures_with_exponential_backoff(self):
        outcomes = [
            RuntimeError("HTTP 503 Service Unavailable"),
            RuntimeError("HTTP 503 Service Unavailable"),
            "success",
        ]
        request = Mock(side_effect=outcomes)
        sleep = Mock()

        result = main.call_with_retry(
            request,
            max_attempts=3,
            base_delay_seconds=1,
            sleep_function=sleep,
        )

        self.assertEqual(result, "success")
        self.assertEqual(request.call_count, 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [1, 2])

    def test_retries_sdk_error_code_format(self):
        request = Mock(side_effect=[RuntimeError("Error code: 500"), "success"])
        sleep = Mock()

        result = main.call_with_retry(request, sleep_function=sleep)

        self.assertEqual(result, "success")
        self.assertEqual(request.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_stops_after_max_attempts_and_logs_exhaustion(self):
        request = Mock(side_effect=RuntimeError("HTTP 503 Service Unavailable"))
        sleep = Mock()

        with self.assertRaises(RuntimeError):
            main.call_with_retry(
                request,
                max_attempts=3,
                base_delay_seconds=1,
                sleep_function=sleep,
                run_id="run-retry",
                round_number=2,
            )

        records = self.read_log_records()
        self.assertEqual(request.call_count, 3)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [1, 2])
        self.assertEqual(
            [record["event"] for record in records],
            ["llm_retry_scheduled", "llm_retry_scheduled", "llm_retry_exhausted"],
        )
        self.assertEqual(records[-1]["attempt"], 3)
        self.assertEqual(records[-1]["max_attempts"], 3)
        self.assertEqual(records[-1]["recovery"], "retry")

    def test_does_not_retry_replan_or_stop_errors(self):
        for message, expected_recovery in [
            ("文件太大，当前限制是 20000 字节。", "replan"),
            ("HTTP 403 Forbidden", "stop"),
        ]:
            with self.subTest(message=message):
                request = Mock(side_effect=RuntimeError(message))
                sleep = Mock()

                with self.assertRaises(RuntimeError):
                    main.call_with_retry(
                        request,
                        max_attempts=3,
                        sleep_function=sleep,
                    )

                self.assertEqual(
                    main.classify_failure(f"错误：{message}"), expected_recovery
                )
                self.assertEqual(request.call_count, 1)
                sleep.assert_not_called()

    def test_rejects_invalid_retry_configuration(self):
        with self.assertRaises(ValueError):
            main.call_with_retry(lambda: "ok", max_attempts=0)
        with self.assertRaises(ValueError):
            main.call_with_retry(lambda: "ok", base_delay_seconds=-1)

    def test_trace_uses_retry_wrapper_for_llm_requests(self):
        completions = SequenceCompletions(
            [
                RuntimeError("HTTP 503 Service Unavailable"),
                make_response("重试后成功"),
            ]
        )
        client = SimpleNamespace(chat=SimpleNamespace(completions=completions))

        with patch.object(agent.time, "sleep") as sleep:
            trace = json.loads(
                main.ask_gpt_with_tools_trace(client, "test-model", "任务")
            )

        records = self.read_log_records()
        self.assertEqual(
            trace["final_answer"],
            "重试后成功\n未配置独立验收，以上为模型答复，任务尚未验收。",
        )
        self.assertEqual(
            trace["retry_policy"],
            {
                "max_attempts": 3,
                "base_delay_seconds": 1,
                "retry_only_when": "retry",
            },
        )
        self.assertEqual(completions.call_count, 2)
        sleep.assert_called_once_with(1)
        retry_record = next(
            record for record in records if record["event"] == "llm_retry_scheduled"
        )
        self.assertEqual(retry_record["round"], 1)
        self.assertEqual(retry_record["attempt"], 1)
        self.assertEqual(retry_record["next_attempt"], 2)


if __name__ == "__main__":
    unittest.main()
