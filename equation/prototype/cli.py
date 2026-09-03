"""Equation command-line interface."""

import json
import os
import sys

from . import agent, agent_logging, config, tools


def parse_tool_arguments(items):
    arguments = {}
    for item in items:
        if "=" not in item:
            return (None, f"错误：工具参数必须使用 key=value 格式：{item}")
        key, value = item.split("=", 1)
        if not key:
            return (None, f"错误：工具参数名不能为空：{item}")
        arguments[key] = value
    return (arguments, None)


def run_tool_call_file(path):
    file_text = tools.read_file(path)
    if file_text.startswith("错误："):
        return file_text
    try:
        tool_call = json.loads(file_text)
    except json.JSONDecodeError as exc:
        return f"错误：tool call JSON 解析失败：{exc}"
    return tools.run_tool_call(tool_call)


def run_tool_result_file(path):
    file_text = tools.read_file(path)
    if file_text.startswith("错误："):
        return file_text
    try:
        tool_call = json.loads(file_text)
    except json.JSONDecodeError as exc:
        return f"错误：tool call JSON 解析失败：{exc}"
    tool_result = tools.build_tool_result(tool_call)
    return json.dumps(tool_result, ensure_ascii=False, indent=2)


def run_tool_history_file(path):
    file_text = tools.read_file(path)
    if file_text.startswith("错误："):
        return file_text
    try:
        tool_call = json.loads(file_text)
    except json.JSONDecodeError as exc:
        return f"错误：tool call JSON 解析失败：{exc}"
    history = tools.build_tool_history(tool_call)
    return json.dumps(history, ensure_ascii=False, indent=2)


def run_offline_agent_file(path):
    file_text = tools.read_file(path)
    if file_text.startswith("错误："):
        return file_text
    try:
        tool_call = json.loads(file_text)
    except json.JSONDecodeError as exc:
        return f"错误：tool call JSON 解析失败：{exc}"
    history = agent.build_offline_agent_history(tool_call)
    return json.dumps(history, ensure_ascii=False, indent=2)


def show_tool_schemas():
    return json.dumps(tools.TOOL_SCHEMAS, ensure_ascii=False, indent=2)


def print_api_error(error, api_style):
    text = config.safe_error_text(error)
    status_code = getattr(error, "status_code", None)
    error_code = getattr(error, "code", None)
    print(f"调用 GPT 失败：{text}")
    print(f"错误类型：{type(error).__name__}")
    if status_code:
        print(f"HTTP 状态码：{status_code}")
    if error_code:
        print(f"错误代码：{error_code}")
    lowered_text = text.lower()
    if "blocked" in lowered_text:
        print("诊断提示：请求已经发到服务端，但被中转服务或网关拦截。")
        print("请优先检查 OPENAI_BASE_URL、OPENAI_MODEL、OPENAI_API_STYLE 是否匹配。")
        if api_style != "chat":
            print('如果你使用中转服务，可以先尝试设置：$env:OPENAI_API_STYLE="chat"')


def main():
    config.load_project_env()
    if len(sys.argv) == 2 and sys.argv[1] == "--config-status":
        print(config.config_status())
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--classify-failure":
        print(agent_logging.classify_failure(" ".join(sys.argv[2:])))
        return
    if len(sys.argv) == 2 and sys.argv[1] == "--show-tools":
        print(show_tool_schemas())
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--tool":
        arguments, error = parse_tool_arguments(sys.argv[3:])
        if error:
            print(error)
            return
        print(tools.dispatch_tool(sys.argv[2], arguments))
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--tool-call-file":
        print(run_tool_call_file(sys.argv[2]))
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--tool-result-file":
        print(run_tool_result_file(sys.argv[2]))
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--tool-history-file":
        print(run_tool_history_file(sys.argv[2]))
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--offline-agent-file":
        print(run_offline_agent_file(sys.argv[2]))
        return
    if len(sys.argv) >= 3 and sys.argv[1] in {"--mini-agent", "--offline-agent"}:
        print(agent.run_mini_agent(" ".join(sys.argv[2:])))
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--agent-chat":
        print(agent.run_agent_chat(" ".join(sys.argv[2:])))
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--agent-chat-trace":
        print(agent.run_agent_chat_trace(" ".join(sys.argv[2:])))
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--read-file":
        print(tools.read_file(sys.argv[2]))
        return
    if len(sys.argv) == 4 and sys.argv[1] == "--write-file":
        print(tools.write_file(sys.argv[2], sys.argv[3]))
        return
    if len(sys.argv) == 5 and sys.argv[1] == "--replace-text":
        print(tools.replace_text(sys.argv[2], sys.argv[3], sys.argv[4]))
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--run-command":
        print(tools.run_command(" ".join(sys.argv[2:])))
        return
    if len(sys.argv) == 2 and sys.argv[1] == "--list-files":
        print(tools.list_files())
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--search-text":
        print(tools.search_text(sys.argv[2]))
        return
    model = os.getenv("OPENAI_MODEL", "gpt-5.5")
    api_style = os.getenv("OPENAI_API_STYLE", "responses").strip().lower()
    if api_style not in {"responses", "chat"}:
        print("OPENAI_API_STYLE 只能设置为 responses 或 chat。")
        sys.exit(1)
    client = config.load_openai_client()
    history = [{"role": "developer", "content": config.SYSTEM_INSTRUCTIONS}]
    print(f"{config.AGENT_NAME} - Coding Agent")
    print("输入 exit 或 quit 退出。")
    print(f"当前模型：{model}")
    print(f"当前 API 模式：{api_style}")
    if os.getenv("OPENAI_BASE_URL"):
        print(f"当前接口地址：{os.getenv('OPENAI_BASE_URL')}")
    while True:
        user_text = input("\n你> ").strip()
        if user_text.lower() in {"exit", "quit"}:
            print("再见。")
            break
        if not user_text:
            continue
        try:
            answer = agent.ask_gpt(client, model, history, user_text, api_style)
        except Exception as exc:
            print_api_error(exc, api_style)
            continue
        print(f"\nGPT> {answer}")
