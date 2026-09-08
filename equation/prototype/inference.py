"""Per-run accounting and the minimal, synchronous Chat model adapter."""

import time
from dataclasses import asdict

from . import config


class RunStopped(Exception):
    def __init__(self, reason):
        self.reason = reason
        message = {
            "cancelled": "收到取消信号",
            "time_budget": "剩余时间不足",
            "model_call_budget": "模型请求预算已耗尽",
            "tool_call_budget": "工具调用预算已耗尽",
            "context_budget": "压缩后上下文仍超出预算",
            "output_budget": "模型输出达到预算限制",
            "no_progress": "检测到重复动作且没有新进展",
            "verification_error": "独立验收无法安全继续",
            "tool_stopped": "工具被拒绝或出现不可自动恢复的错误",
            "incomplete_response": "模型响应不完整或已拒绝请求",
        }.get(reason, reason)
        super().__init__(message)


class RunBudget:
    def __init__(
        self, limits, clock=None, cancelled=None, *, restored=None, checkpoint=None
    ):
        if not isinstance(limits, config.BudgetLimits):
            raise ValueError("limits must be BudgetLimits.")
        self.limits = limits
        self.clock = clock if clock is not None else time.monotonic
        self.cancelled = cancelled
        self.started = self.clock()
        self.model_calls = 0
        self.tool_calls = 0
        self.output_chars = 0
        self.usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        self.usage_responses = 0
        self.usage_complete = True
        self.checkpoint = checkpoint
        if restored is not None:
            if restored["limits"] != asdict(limits):
                raise ValueError("cannot change a durable task budget")
            self.started -= restored["elapsed_seconds"]
            for name in (
                "model_calls",
                "tool_calls",
                "output_chars",
                "usage_responses",
            ):
                setattr(self, name, restored[name])
            self.usage = dict(restored["reported_usage"])
            self.usage_complete = restored["usage_complete"]

    def save(self):
        if self.checkpoint is not None:
            self.checkpoint(self.snapshot())

    def remaining_seconds(self):
        return max(0, self.limits.max_seconds - (self.clock() - self.started))

    def check(self):
        if self.cancelled is not None and self.cancelled():
            raise RunStopped("cancelled")
        if self.remaining_seconds() <= 0:
            raise RunStopped("time_budget")

    def before_model(self):
        self.check()
        if self.model_calls >= self.limits.max_model_calls:
            raise RunStopped("model_call_budget")
        if self.output_chars >= self.limits.max_output_chars:
            raise RunStopped("output_budget")
        self.model_calls += 1
        self.save()

    def before_tool(self):
        self.check()
        if self.tool_calls >= self.limits.max_tool_calls:
            raise RunStopped("tool_call_budget")
        self.tool_calls += 1
        self.save()

    def wait_before_retry(self, seconds, sleep):
        self.check()
        if self.model_calls >= self.limits.max_model_calls:
            raise RunStopped("model_call_budget")
        if seconds >= self.remaining_seconds():
            raise RunStopped("time_budget")
        sleep(seconds)
        self.check()

    def record_response(self, response, output_chars):
        self.output_chars += output_chars
        usage = getattr(response, "usage", None)
        values = {name: getattr(usage, name, None) for name in self.usage}
        if all(type(value) is int and value >= 0 for value in values.values()):
            self.usage_responses += 1
            for name, value in values.items():
                self.usage[name] += value
        else:
            self.usage_complete = False
        self.save()
        self.check()
        if self.output_chars > self.limits.max_output_chars:
            raise RunStopped("output_budget")

    def snapshot(self):
        complete = (
            self.usage_complete
            and self.usage_responses == self.model_calls
            and self.model_calls > 0
        )
        return {
            "limits": asdict(self.limits),
            "model_calls": self.model_calls,
            "tool_calls": self.tool_calls,
            "output_chars": self.output_chars,
            "elapsed_seconds": max(0, self.clock() - self.started),
            "usage_complete": complete,
            "usage": (
                dict(self.usage) if complete else {name: None for name in self.usage}
            ),
            "reported_usage": dict(self.usage),
            "usage_responses": self.usage_responses,
        }


class ChatModelAdapter:
    """Capabilities are caller-declared, never inferred from a model name.

    Custom clients without with_options must perform exactly one attempt per
    create call and honor timeout. The official SDK's internal retry is disabled.
    """

    def __init__(
        self,
        client,
        model,
        *,
        reasoning_effort=None,
        supported_reasoning_efforts=(),
        max_completion_tokens=None,
        supports_output_limit=False
    ):
        self.model = model
        self.settings = {}
        if reasoning_effort is not None:
            if reasoning_effort not in supported_reasoning_efforts:
                raise ValueError(
                    "Requested reasoning_effort is not declared supported."
                )
            self.settings["reasoning_effort"] = reasoning_effort
        if max_completion_tokens is not None:
            if (
                supports_output_limit is not True
                or type(max_completion_tokens) is not int
                or max_completion_tokens <= 0
            ):
                raise ValueError(
                    "max_completion_tokens requires explicit support and a positive integer."
                )
            self.settings["max_completion_tokens"] = max_completion_tokens
        self.client = (
            client.with_options(max_retries=0)
            if callable(getattr(client, "with_options", None))
            else client
        )
        self.sent_settings = None

    def describe_settings(self):
        return {
            "requested": dict(self.settings),
            "sent": self.sent_settings,
            "effective": None,
        }

    def request(self, messages, tool_schemas, budget):
        budget.before_model()
        self.sent_settings = dict(self.settings)
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tool_schemas,
            tool_choice="auto",
            timeout=budget.remaining_seconds(),
            **self.settings,
        )
        # Validate the entire batch before permitting any tool side effect.
        if not getattr(response, "choices", None):
            raise ValueError("Model response has no choices.")
        choice = response.choices[0]
        message = choice.message
        content = message.content or ""
        calls = message.tool_calls or []
        if not isinstance(content, str):
            raise ValueError("Model content must be text.")
        seen = set()
        for call in calls:
            if (
                not isinstance(call.id, str)
                or not call.id
                or call.id in seen
                or call.type != "function"
                or not isinstance(call.function.name, str)
                or not isinstance(call.function.arguments, str)
            ):
                raise ValueError("Invalid model tool call envelope.")
            seen.add(call.id)
        budget.record_response(
            response,
            len(content)
            + sum(
                len(call.id)
                + len(call.type)
                + len(call.function.name)
                + len(call.function.arguments)
                for call in calls
            ),
        )
        finish = getattr(choice, "finish_reason", None)
        if finish in ("length", "content_filter") or getattr(message, "refusal", None):
            raise RunStopped("incomplete_response")
        return message
