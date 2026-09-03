"""Offline and model-backed Equation agent loops."""

import json
import os
import time
import uuid

from . import agent_logging, config, context, tools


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
            sleep_function(delay_seconds)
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


def ask_gpt_with_tools(client, model, user_text, max_steps=10):
    messages = [
        {"role": "system", "content": config.SYSTEM_INSTRUCTIONS},
        {"role": "user", "content": user_text},
    ]
    for _ in range(max_steps):
        request_messages, _context_info = context.compact_agent_messages(messages)
        response = call_with_retry(
            lambda: client.chat.completions.create(
                model=model,
                messages=request_messages,
                tools=tools.to_chat_tools(),
                tool_choice="auto",
            )
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return message.content or ""
        messages.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in tool_calls
                ],
            }
        )
        for tool_call in tool_calls:
            arguments = tools.parse_tool_call_arguments(tool_call.function.arguments)
            result = tools.dispatch_tool(tool_call.function.name, arguments)
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": result}
            )
    return "达到最大工具调用轮数，已停止。请根据最后一次 tool result 判断当前任务是否已经足够回答。"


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


def ask_gpt_with_tools_trace(client, model, user_text, max_steps=10):
    run_id = uuid.uuid4().hex
    messages = [
        {"role": "system", "content": config.SYSTEM_INSTRUCTIONS},
        {"role": "user", "content": user_text},
    ]
    trace = {
        "run_id": run_id,
        "task": user_text,
        "api_style": "chat",
        "model": model,
        "max_steps": max_steps,
        "retry_policy": {
            "max_attempts": config.LLM_MAX_ATTEMPTS,
            "base_delay_seconds": config.LLM_RETRY_BASE_DELAY_SECONDS,
            "retry_only_when": "retry",
        },
        "context_policy": {
            "max_chars": config.CONTEXT_MAX_CHARS,
            "measurement": "JSON 字符数，用作 token 的简单近似值",
            "strategy": "保留 system/user 和最近完整轮次，摘要较早轮次",
        },
        "context_compactions": [],
        "log_file": str(
            agent_logging.agent_log_path().relative_to(config.PROJECT_ROOT)
        ),
        "tools_sent_to_llm": [schema["name"] for schema in tools.TOOL_SCHEMAS],
        "loop": "用户任务 -> LLM 选择工具 -> Python 执行工具 -> tool result 回传 LLM -> LLM 继续或总结",
        "rounds": [],
    }
    agent_logging.log_agent_event(
        run_id,
        "agent_started",
        task_chars=len(user_text),
        model=model,
        max_steps=max_steps,
    )
    round_index = 0
    try:
        for round_index in range(1, max_steps + 1):
            request_messages, context_info = context.compact_agent_messages(messages)
            if context_info["compressed"]:
                context_event = {"round": round_index, **context_info}
                trace["context_compactions"].append(context_event)
                agent_logging.log_agent_event(
                    run_id,
                    "context_compacted",
                    round_number=round_index,
                    before_chars=context_info["before_chars"],
                    after_chars=context_info["after_chars"],
                    removed_rounds=context_info["removed_rounds"],
                    kept_rounds=context_info["kept_rounds"],
                    over_budget=context_info["over_budget"],
                )
            response = call_with_retry(
                lambda: client.chat.completions.create(
                    model=model,
                    messages=request_messages,
                    tools=tools.to_chat_tools(),
                    tool_choice="auto",
                ),
                run_id=run_id,
                round_number=round_index,
            )
            message = response.choices[0].message
            tool_calls = message.tool_calls or []
            agent_logging.log_agent_event(
                run_id,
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
            if not tool_calls:
                round_info["finish"] = "final_answer"
                trace["rounds"].append(round_info)
                trace["final_answer"] = message.content or ""
                agent_logging.log_agent_event(
                    run_id,
                    "agent_finished",
                    round_number=round_index,
                    status="completed",
                    final_answer_chars=len(message.content or ""),
                )
                return json.dumps(trace, ensure_ascii=False, indent=2)
            messages.append(
                {
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tool_call.id,
                            "type": tool_call.type,
                            "function": {
                                "name": tool_call.function.name,
                                "arguments": tool_call.function.arguments,
                            },
                        }
                        for tool_call in tool_calls
                    ],
                }
            )
            for tool_call in tool_calls:
                arguments = tools.parse_tool_call_arguments(
                    tool_call.function.arguments
                )
                agent_logging.log_agent_event(
                    run_id,
                    "tool_call",
                    round_number=round_index,
                    tool_name=tool_call.function.name,
                    arguments=agent_logging.sanitize_tool_arguments(arguments),
                )
                result = tools.dispatch_tool(tool_call.function.name, arguments)
                recovery = agent_logging.classify_failure(result)
                agent_logging.log_agent_event(
                    run_id,
                    "tool_result",
                    round_number=round_index,
                    tool_name=tool_call.function.name,
                    status=agent_logging.tool_result_status(result),
                    recovery=recovery,
                    result_chars=len(result),
                )
                round_info["tool_calls"].append(
                    {
                        "id": tool_call.id,
                        "name": tool_call.function.name,
                        "arguments": arguments,
                        "raw_arguments": tool_call.function.arguments,
                        "result_preview": agent_logging.preview_text(result),
                        "recovery": recovery,
                    }
                )
                messages.append(
                    {"role": "tool", "tool_call_id": tool_call.id, "content": result}
                )
            trace["rounds"].append(round_info)
        trace["final_answer"] = build_trace_max_steps_summary(trace)
        agent_logging.log_agent_event(
            run_id,
            "agent_finished",
            round_number=round_index,
            status="max_steps",
            final_answer_chars=len(trace["final_answer"]),
        )
        return json.dumps(trace, ensure_ascii=False, indent=2)
    except Exception as exc:
        safe_message = agent_logging.preview_text(
            config.safe_error_text(exc), max_chars=400
        )
        agent_logging.log_agent_event(
            run_id,
            "agent_error",
            round_number=round_index or None,
            error_type=type(exc).__name__,
            error_message=safe_message,
            recovery=agent_logging.classify_failure(f"错误：{safe_message}"),
        )
        raise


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
