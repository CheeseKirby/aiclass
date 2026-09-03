"""Structured agent event logging and failure classification."""

import json
from pathlib import Path
from datetime import datetime, timezone

from . import config, tools


def preview_text(text, max_chars=1200):
    if len(text) <= max_chars:
        return text
    return f"{text[:max_chars]}\n...（已截断，原始长度 {len(text)} 字符）"


def agent_log_path():
    return config.PROJECT_ROOT / "logs" / "agent-events.jsonl"


def sanitize_tool_arguments(arguments):
    safe_arguments = {}
    for key, value in arguments.items():
        if key == "path":
            path = Path(str(value))
            if tools.is_sensitive_file(path):
                safe_arguments[key] = "[sensitive path]"
            else:
                safe_arguments[key] = preview_text(str(value), max_chars=240)
            continue
        if isinstance(value, str):
            safe_arguments[key] = {"redacted": True, "chars": len(value)}
        else:
            safe_arguments[key] = {"redacted": True, "type": type(value).__name__}
    return safe_arguments


def tool_result_status(result):
    if result.startswith("错误："):
        return "error"
    for line in result.splitlines():
        if line.startswith("exit code："):
            return "ok" if line == "exit code：0" else "error"
    return "ok"


def classify_failure(result):
    text = str(result)
    lowered = text.lower()
    if tool_result_status(text) == "ok":
        return "ok"
    stop_markers = (
        "不允许",
        "只能",
        "只允许",
        "白名单",
        "权限",
        "blocked",
        "http 400",
        "http 401",
        "http 403",
        "forbidden",
        "unauthorized",
    )
    if any((marker in lowered for marker in stop_markers)):
        return "stop"
    retry_markers = (
        "http 429",
        "http 500",
        "http 502",
        "http 503",
        "http 504",
        "error code: 429",
        "error code: 500",
        "error code: 502",
        "error code: 503",
        "error code: 504",
        "status code: 429",
        "status code: 500",
        "status code: 502",
        "status code: 503",
        "status code: 504",
        "too many requests",
        "rate limit",
        "service unavailable",
        "temporarily unavailable",
        "connection reset",
        "connection aborted",
        "gateway timeout",
    )
    if any((marker in lowered for marker in retry_markers)):
        return "retry"
    replan_markers = (
        "文件太大",
        "文件不存在",
        "old_text",
        "命令超时",
        "需要 path 参数",
        "需要 content 参数",
        "需要 keyword 参数",
        "需要 command 参数",
        "未知工具",
        "命令解析失败",
        "utf-8",
        "exit code：",
    )
    if any((marker in lowered for marker in replan_markers)):
        return "replan"
    return "stop"


def log_agent_event(run_id, event, round_number=None, **fields):
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "event": event,
    }
    if round_number is not None:
        record["round"] = round_number
    record.update(fields)
    log_path = agent_log_path()
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as exc:
        return f"错误：写入日志失败：{config.safe_error_text(exc)}"
    return None
