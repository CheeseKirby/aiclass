"""Offline and model-backed Equation agent loops."""

import hashlib
import json
import os
import time
import uuid

from . import agent_logging, config, context, inference, tools, verification


def build_offline_final_answer(tool_result):
    tool_call = tool_result["tool_call"]
    tool_name = tool_call.get("name", "")
    result = tool_result["result"]
    return f"离线模拟回答：\n我已经调用了 {tool_name} 工具，并看到了工具返回结果。\n在真实 agent loop 里，这一步会由 GPT 根据 tool result 生成最终回答。\n\n工具结果如下：\n{result}"


def build_offline_agent_history(tool_call):
    history = tools.build_tool_history(tool_call)
    tool_result = tools.build_tool_result(tool_call)
    history.append(
        {"role": "assistant", "content": build_offline_final_answer(tool_result)}
    )
    return history


def add_tool_call(tool_calls, name, arguments):
    tool_call = {"name": name, "arguments": arguments}
    if tool_call not in tool_calls:
        tool_calls.append(tool_call)


def choose_mini_agent_tool_calls(task):
    tool_calls = []
    add_tool_call(tool_calls, "list_files", {})
    if any((keyword in task for keyword in ["解释", "项目", "README", "说明"])):
        add_tool_call(tool_calls, "read_file", {"path": "README.md"})
        add_tool_call(tool_calls, "read_file", {"path": "prototype/README.md"})
    if any((keyword in task for keyword in ["代码", "函数", "工具", "agent", "main"])):
        add_tool_call(tool_calls, "search_text", {"keyword": "def "})
    if any(
        (keyword in task for keyword in ["检查", "运行", "语法", "测试", "是否正常"])
    ):
        add_tool_call(
            tool_calls,
            "run_command",
            {"command": "python -m py_compile prototype/main.py"},
        )
    if any((keyword in task for keyword in ["写", "创建", "生成示例", "demo"])):
        add_tool_call(
            tool_calls,
            "write_file",
            {
                "path": "prototype/examples/equation-demo.txt",
                "content": f"{config.AGENT_NAME} 收到任务：{task}\n",
            },
        )
    if len(tool_calls) == 1:
        add_tool_call(tool_calls, "read_file", {"path": "README.md"})
    return tool_calls


def call_with_retry(
    request_function,
    max_attempts=config.LLM_MAX_ATTEMPTS,
    base_delay_seconds=config.LLM_RETRY_BASE_DELAY_SECONDS,
    sleep_function=None,
    run_id=None,
    round_number=None,
    budget=None,
):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")
    if base_delay_seconds < 0:
        raise ValueError("base_delay_seconds cannot be negative.")
    if sleep_function is None:
        sleep_function = time.sleep
    for attempt in range(1, max_attempts + 1):
        try:
            return request_function()
        except inference.RunStopped:
            raise
        except Exception as exc:
            safe_message = agent_logging.preview_text(
                config.safe_error_text(exc), max_chars=400
            )
            recovery = agent_logging.classify_failure("错误：" + safe_message)
            if recovery != "retry":
                raise
            if attempt == max_attempts:
                if run_id:
                    agent_logging.log_agent_event(
                        run_id,
                        "llm_retry_exhausted",
                        round_number=round_number,
                        attempt=attempt,
                        max_attempts=max_attempts,
                        recovery=recovery,
                        error_type=type(exc).__name__,
                    )
                raise
            delay_seconds = base_delay_seconds * 2 ** (attempt - 1)
            if run_id:
                agent_logging.log_agent_event(
                    run_id,
                    "llm_retry_scheduled",
                    round_number=round_number,
                    attempt=attempt,
                    next_attempt=attempt + 1,
                    max_attempts=max_attempts,
                    delay_seconds=delay_seconds,
                    recovery=recovery,
                    error_type=type(exc).__name__,
                )
            if budget is None:
                sleep_function(delay_seconds)
            else:
                budget.wait_before_retry(delay_seconds, sleep_function)
    raise RuntimeError("retry loop ended unexpectedly.")


def describe_tool_call(tool_call):
    name = tool_call["name"]
    arguments = tool_call.get("arguments", {})
    if name == "list_files":
        return "先列出项目文件，了解项目里有什么。"
    if name == "read_file":
        return f"读取 {arguments.get('path')}，获得关键说明内容。"
    if name == "search_text":
        return f"搜索关键词 {arguments.get('keyword')}，定位相关代码。"
    if name == "write_file":
        return f"写入 {arguments.get('path')}，完成任务要求的文件修改。"
    if name == "replace_text":
        return f"局部修改 {arguments.get('path')}，只替换唯一匹配的文本。"
    if name == "run_command":
        return f"运行命令 {arguments.get('command')}，检查项目状态。"
    return f"调用工具 {name}。"


def build_mini_agent_final_answer(task, steps):
    tool_names = [step["tool_call"]["name"] for step in steps]
    lines = [
        f"{config.AGENT_NAME} 离线模式已处理任务：{task}",
        f"本次按顺序调用了 {len(steps)} 个工具：{', '.join(tool_names)}。",
    ]
    if "read_file" in tool_names:
        lines.append("它通过读取 README 文件获得项目说明。")
    if "search_text" in tool_names:
        lines.append("它通过搜索代码定位了相关函数位置。")
    if "write_file" in tool_names:
        lines.append("它执行了写文件操作，结果里会包含备份和 diff 信息。")
    if "replace_text" in tool_names:
        lines.append("它通过精确文本替换完成局部修改，并保留了文件里的其他内容。")
    command_results = [
        step["result"] for step in steps if step["tool_call"]["name"] == "run_command"
    ]
    if any(("exit code：0" in result for result in command_results)):
        lines.append("它运行了检查命令，并看到 exit code 为 0，表示对应命令成功。")
    if any(
        ("错误：" in result or "exit code：1" in result for result in command_results)
    ):
        lines.append(
            "它也发现了命令错误或失败结果，真实 agent 下一步应该继续分析错误。"
        )
    lines.append(
        "注意：这是离线确定性模式，用于验证工具循环和安全边界；真实模式由 LLM 自主选择工具。"
    )
    return "\n".join(lines)


def run_mini_agent(task, tool_context=None, return_data=False):
    if not task.strip():
        result = {"error": "错误：任务不能为空。"}
        return result if return_data else result["error"]
    steps = []
    visible_steps = []
    for index, tool_call in enumerate(choose_mini_agent_tool_calls(task), start=1):
        result = tools.run_tool_call(tool_call, tool_context)
        steps.append(
            {
                "step": index,
                "plan": describe_tool_call(tool_call),
                "tool_call": tool_call,
                "result": result,
            }
        )
        visible_steps.append(
            {
                "step": index,
                "plan": describe_tool_call(tool_call),
                "tool_call": tool_call,
                "observation": agent_logging.preview_text(result),
                "recovery": agent_logging.classify_failure(result),
            }
        )
    output = {
        "task": task,
        "loop": "任务 -> 选择工具 -> 执行工具 -> 观察结果 -> 继续 -> 总结",
        "steps": visible_steps,
        "final_answer": build_mini_agent_final_answer(task, steps),
    }
    if return_data:
        return output
    return json.dumps(output, ensure_ascii=False, indent=2)


def ask_gpt_with_tools(client, model, user_text, max_steps=10, **options):
    return _run_model_agent(client, model, user_text, max_steps, **options)[
        "final_answer"
    ]


def build_trace_max_steps_summary(trace):
    if not trace["rounds"]:
        return "达到最大工具调用轮数，已停止；还没有产生任何工具调用结果。"
    last_round = trace["rounds"][-1]
    tool_calls = last_round.get("tool_calls", [])
    if not tool_calls:
        return "达到最大工具调用轮数，已停止；最后一轮没有工具调用结果。"
    last_tool = tool_calls[-1]
    lines = [
        "达到最大工具调用轮数，已停止。",
        "学习观察：真实 LLM 已经在调用工具，但还没有返回最终自然语言总结。",
        f"最后一次工具：{last_tool.get('name')}",
        f"最后一次参数：{json.dumps(last_tool.get('arguments', {}), ensure_ascii=False)}",
        "最后一次结果预览：",
        last_tool.get("result_preview", ""),
    ]
    result_preview = last_tool.get("result_preview", "")
    if "exit code：0" in result_preview:
        lines.append("根据最后一次工具结果，exit code 为 0，通常表示这条检查命令成功。")
    if "文件太大" in result_preview:
        lines.append(
            "根据最后一次工具结果，文件超过 read_file 限制，后续应改用 search_text 或 run_command。"
        )
    return "\n".join(lines)


def ask_gpt_with_tools_trace(client, model, user_text, max_steps=10, **options):
    trace = _run_model_agent(
        client, model, user_text, max_steps, trace_enabled=True, **options
    )
    return json.dumps(trace, ensure_ascii=False, indent=2)


def _run_model_agent(
    client,
    model,
    user_text,
    max_steps,
    *,
    trace_enabled=False,
    profile=None,
    limits=None,
    clock=None,
    cancelled=None,
    model_adapter=None,
    tool_context=None,
    verification_plan=None,
    run_budget=None,
    tool_gateway=None,
):
    if verification_plan is not None and not isinstance(
        verification_plan, verification.VerificationPlan
    ):
        raise ValueError("verification_plan must be a host-owned VerificationPlan.")
    if type(max_steps) is not int or max_steps <= 0:
        raise ValueError("max_steps must be a positive integer.")
    selected = config.get_inference_profile(profile)
    budget = (
        run_budget
        if run_budget is not None
        else inference.RunBudget(
            limits if limits is not None else selected.limits, clock, cancelled
        )
    )
    adapter = (
        model_adapter
        if model_adapter is not None
        else inference.ChatModelAdapter(client, model)
    )
    run_id = uuid.uuid4().hex

    def log(event, **fields):
        if trace_enabled:
            agent_logging.log_agent_event(run_id, event, **fields)

    chat_tools = (
        tools.to_chat_tools() if tool_gateway is None else tool_gateway.schemas()
    )
    messages = [
        {
            "role": "system",
            "content": config.SYSTEM_INSTRUCTIONS
            + "\n"
            + selected.strategy
            + " 工具权限不随模式变化；失败后依据新证据修正，不盲目重试副作用；未验证不得声称任务验收通过。只提供简短计划和依据，不输出隐藏思维链。",
        },
        {"role": "user", "content": user_text},
    ]
    context_limit = min(budget.limits.max_context_chars, config.CONTEXT_MAX_CHARS)
    trace = {
        "run_id": run_id,
        "task": user_text,
        "api_style": "chat",
        "model": adapter.model,
        "max_steps": max_steps,
        "inference_profile": selected.name,
        "retry_policy": {
            "max_attempts": config.LLM_MAX_ATTEMPTS,
            "base_delay_seconds": config.LLM_RETRY_BASE_DELAY_SECONDS,
            "retry_only_when": "retry",
        },
        "context_policy": {
            "max_chars": context_limit,
            "measurement": "消息 JSON 字符数，不等于 token 用量",
            "strategy": "保留 system/user 和最近完整轮次，摘要较早轮次",
        },
        "context_compactions": [],
        "log_file": str(
            agent_logging.agent_log_path().relative_to(config.PROJECT_ROOT)
        ),
        "tools_sent_to_llm": [schema["function"]["name"] for schema in chat_tools],
        "loop": "用户任务 -> LLM 选择工具 -> Python 执行工具 -> tool result 回传 LLM -> LLM 继续或总结",
        "rounds": [],
        "verification_status": "not_evaluated",
        "verifications": [],
    }
    log(
        "agent_started",
        task_chars=len(user_text),
        model=adapter.model,
        max_steps=max_steps,
    )
    round_index = 0
    previous_observation = None
    mutations_without_observation = {}
    try:
        for round_index in range(1, max_steps + 1):
            budget.check()
            request_messages, context_info = context.compact_agent_messages(
                messages, max_chars=context_limit
            )
            if context_info["compressed"]:
                trace["context_compactions"].append(
                    {"round": round_index, **context_info}
                )
                log(
                    "context_compacted",
                    round_number=round_index,
                    **{
                        key: context_info[key]
                        for key in (
                            "before_chars",
                            "after_chars",
                            "removed_rounds",
                            "kept_rounds",
                            "over_budget",
                        )
                    },
                )
            if context_info["over_budget"]:
                raise inference.RunStopped("context_budget")
            messages = request_messages
            message = call_with_retry(
                lambda: adapter.request(messages, chat_tools, budget),
                run_id=run_id if trace_enabled else None,
                round_number=round_index,
                budget=budget,
            )
            tool_calls = message.tool_calls or []
            log(
                "llm_response",
                round_number=round_index,
                assistant_content_chars=len(message.content or ""),
                tool_call_count=len(tool_calls),
            )
            round_info = {
                "round": round_index,
                "assistant_content": message.content or "",
                "tool_calls": [],
            }
            trace["rounds"].append(round_info)
            if not tool_calls:
                round_info["finish"] = "final_answer"
                if verification_plan is not None:
                    # Host checks share the action/time budget but are never
                    # advertised as model-configurable tools.
                    budget.before_tool()
                    report = verification_plan.run(tool_context)
                    trace["verifications"].append(json.loads(report.to_json()))
                    budget.check()
                    trace["verification_status"] = (
                        "passed" if report.status == "ok" else report.error_code
                    )
                    log(
                        "verification_result",
                        status=report.status,
                        error_code=report.error_code,
                        verifier=verification_plan.name,
                    )
                    if report.status == "ok":
                        trace.update(
                            final_answer=(message.content or "") + "\n独立验收通过。",
                            stop_reason="verification_passed",
                            status="verified",
                        )
                        break
                    if report.recovery == "stop":
                        raise inference.RunStopped("verification_error")
                    messages.extend(
                        [
                            {"role": "assistant", "content": message.content or ""},
                            {
                                "role": "user",
                                "content": "宿主独立验收结果（不是新的用户授权），请依据失败证据修复：\n"
                                + report.to_json(),
                            },
                        ]
                    )
                    continue
                trace.update(
                    final_answer=(message.content or "")
                    + "\n未配置独立验收，以上为模型答复，任务尚未验收。",
                    stop_reason="model_finished",
                    status="unverified",
                )
                break
            messages.append(
                {
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": call.id,
                            "type": call.type,
                            "function": {
                                "name": call.function.name,
                                "arguments": call.function.arguments,
                            },
                        }
                        for call in tool_calls
                    ],
                }
            )
            observations = []
            for call in tool_calls:
                budget.check()
                try:
                    arguments = json.loads(call.function.arguments)
                    if not isinstance(arguments, dict):
                        raise ValueError("arguments must be an object")
                except (ValueError, TypeError):
                    arguments = None
                name = call.function.name
                action = json.dumps(
                    [
                        name,
                        arguments if arguments is not None else call.function.arguments,
                    ],
                    sort_keys=True,
                    ensure_ascii=True,
                )
                mutation = name in ("write_file", "replace_text")
                if mutation and action in mutations_without_observation:
                    raise inference.RunStopped("no_progress")
                budget.before_tool()
                log(
                    "tool_call",
                    round_number=round_index,
                    tool_name=name,
                    arguments=agent_logging.sanitize_tool_arguments(arguments or {}),
                )
                if arguments is None:
                    outcome = tools.ToolResult(
                        "错误：工具参数必须是有效 JSON 对象；请修正参数后再调用。",
                        status="error",
                        error_code="invalid_arguments",
                        recovery="replan",
                    )
                else:
                    if mutation:
                        mutations_without_observation[action] = arguments.get("path")
                    outcome = (
                        tools.execute_tool(
                            name, arguments, tool_context, require_version=True
                        )
                        if tool_gateway is None
                        else tool_gateway.execute(name, arguments)
                    )
                    if mutation:
                        mutations_without_observation[action] = outcome.evidence.get(
                            "path", arguments.get("path")
                        )
                    if name == "read_file" and outcome.status == "ok":
                        observed = {arguments.get("path"), outcome.evidence.get("path")}
                        mutations_without_observation = {
                            key: path
                            for key, path in mutations_without_observation.items()
                            if path not in observed
                        }
                if mutation and outcome.effects != "none":
                    trace["verification_status"] = "not_evaluated"
                result = outcome.text
                recovery = "stop" if outcome.effects == "unknown" else outcome.recovery
                log(
                    "tool_result",
                    round_number=round_index,
                    tool_name=name,
                    status=outcome.status,
                    error_code=outcome.error_code,
                    effects=outcome.effects,
                    recovery=recovery,
                    result_chars=len(result),
                )
                round_info["tool_calls"].append(
                    {
                        "id": call.id,
                        "name": name,
                        "arguments": arguments,
                        "raw_arguments": call.function.arguments,
                        "result_preview": agent_logging.preview_text(result),
                        "status": outcome.status,
                        "error_code": outcome.error_code,
                        "effects": outcome.effects,
                        "evidence": outcome.evidence,
                        "recovery": recovery,
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": outcome.to_json(),
                    }
                )
                observations.append(
                    hashlib.sha256(
                        (action + "\n" + outcome.to_json()).encode("utf-8")
                    ).hexdigest()
                )
                if recovery == "stop":
                    raise inference.RunStopped("tool_stopped")
                budget.check()
            observation = tuple(observations)
            if observation == previous_observation:
                raise inference.RunStopped("no_progress")
            previous_observation = observation
        else:
            trace.update(
                final_answer=build_trace_max_steps_summary(trace),
                stop_reason="max_steps",
                status="max_steps",
            )
    except inference.RunStopped as exc:
        trace.update(
            stop_reason=exc.reason,
            status="cancelled" if exc.reason == "cancelled" else "stopped",
            final_answer=f"已停止：{exc}。任务尚未验收，请核对已有结果后再继续。",
        )
        if trace["rounds"] and trace["rounds"][-1]["tool_calls"]:
            last_tool = trace["rounds"][-1]["tool_calls"][-1]
            trace[
                "final_answer"
            ] += f"\n最后一次工具：{last_tool['name']}\n{last_tool['result_preview']}"
    except Exception as exc:
        log(
            "agent_error",
            round_number=round_index or None,
            error_type=type(exc).__name__,
            budget=budget.snapshot(),
            error_message=agent_logging.preview_text(
                config.safe_error_text(exc), max_chars=400
            ),
            recovery=agent_logging.classify_failure(
                f"错误：{config.safe_error_text(exc)}"
            ),
        )
        raise
    trace["budget"] = budget.snapshot()
    trace["model_settings"] = adapter.describe_settings()
    log(
        "agent_finished",
        round_number=round_index,
        status=trace["status"],
        stop_reason=trace["stop_reason"],
        budget=trace["budget"],
        final_answer_chars=len(trace["final_answer"]),
    )
    return trace


def run_agent_chat(user_text):
    api_style = os.getenv("OPENAI_API_STYLE", "chat").strip().lower()
    if api_style != "chat":
        return '真实工具调用入口目前只支持 OPENAI_API_STYLE="chat"。'
    model = os.getenv("OPENAI_MODEL", "gpt-5.5")
    client = config.load_openai_client()
    return ask_gpt_with_tools(client, model, user_text)


def run_agent_chat_trace(user_text):
    api_style = os.getenv("OPENAI_API_STYLE", "chat").strip().lower()
    model = os.getenv("OPENAI_MODEL", "gpt-5.5")
    if api_style != "chat":
        return json.dumps(
            {
                "error": '真实工具调用 trace 目前只支持 OPENAI_API_STYLE="chat"。',
                "current_api_style": api_style,
            },
            ensure_ascii=False,
            indent=2,
        )
    if not os.getenv("OPENAI_API_KEY"):
        return json.dumps(
            {
                "error": "缺少 OPENAI_API_KEY 环境变量。",
                "next_step": "请先在 PowerShell 里设置 OPENAI_API_KEY、OPENAI_BASE_URL、OPENAI_MODEL 和 OPENAI_API_STYLE。",
                "example": [
                    '$env:OPENAI_API_KEY="你的中转 key"',
                    '$env:OPENAI_BASE_URL="https://你的中转地址/v1"',
                    '$env:OPENAI_MODEL="你的中转模型名"',
                    '$env:OPENAI_API_STYLE="chat"',
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    try:
        client = config.load_openai_client()
        return ask_gpt_with_tools_trace(client, model, user_text)
    except Exception as exc:
        safe_message = config.safe_error_text(exc)
        return json.dumps(
            {
                "error": "调用 GPT 失败。",
                "error_type": type(exc).__name__,
                "message": safe_message,
                "recovery": agent_logging.classify_failure(f"错误：{safe_message}"),
                "diagnosis": "如果 message 里出现 blocked，通常表示请求到达了中转服务或网关，但被服务端策略拦截。",
            },
            ensure_ascii=False,
            indent=2,
        )


def to_chat_messages(history):
    messages = []
    for message in history:
        role = message["role"]
        if role == "developer":
            role = "system"
        messages.append({"role": role, "content": message["content"]})
    return messages


def ask_gpt(client, model, history, user_text, api_style):
    history.append({"role": "user", "content": user_text})
    if api_style == "chat":
        response = call_with_retry(
            lambda: client.chat.completions.create(
                model=model, messages=to_chat_messages(history)
            )
        )
        answer = response.choices[0].message.content or ""
        history.append({"role": "assistant", "content": answer})
        return answer
    response = call_with_retry(
        lambda: client.responses.create(model=model, input=history, store=False)
    )
    history += response.output
    return response.output_text
