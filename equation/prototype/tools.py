"""Project-scoped tools and tool-protocol helpers."""

import difflib
import json
import os
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from . import config


TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "list_files",
        "description": "列出当前项目目录里的文件。",
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "read_file",
        "description": "读取当前项目目录里的 UTF-8 文本文件。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "要读取的文件路径，例如 README.md 或 prototype/main.py。",
                }
            },
            "required": ["path"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "search_text",
        "description": "在当前项目目录里搜索关键词，并返回匹配的文件路径和行号。",
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "要搜索的关键词，例如 read_file。",
                }
            },
            "required": ["keyword"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "write_file",
        "description": "写入当前项目目录里的 UTF-8 文本文件。已有文件会先创建 .bak 备份。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "要写入的文件路径，例如 prototype/examples/demo.txt。",
                },
                "content": {
                    "type": "string",
                    "description": "要写入文件的完整文本内容。",
                },
            },
            "required": ["path", "content"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "replace_text",
        "description": "在当前项目文件中精确替换唯一匹配的文本，并保留其他内容。修改前会创建 .bak 备份。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "要修改的文件路径，例如 prototype/hello.py。",
                },
                "old_text": {
                    "type": "string",
                    "description": "文件中必须只出现一次的原文本。",
                },
                "new_text": {
                    "type": "string",
                    "description": "用于替换 old_text 的新文本。",
                },
            },
            "required": ["path", "old_text", "new_text"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "run_command",
        "description": "在当前项目目录里运行受限命令，并返回 stdout、stderr 和 exit code。",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "要运行的命令。当前只允许安全范围内的 python、pytest、git diff。",
                }
            },
            "required": ["command"],
            "additionalProperties": False,
        },
    },
]


@dataclass(frozen=True)
class ToolContext:
    """Explicit workspace boundary for tool execution."""

    project_root: Path

    def __post_init__(self):
        root = Path(self.project_root).resolve()
        if not root.is_dir():
            raise ValueError(f"tool project root is not a directory: {root}")
        object.__setattr__(self, "project_root", root)

    @classmethod
    def default(cls):
        return cls(config.PROJECT_ROOT)


def resolve_project_path(path, action="操作", tool_context=None):
    context = tool_context or ToolContext.default()
    requested_path = Path(path)
    if not requested_path.is_absolute():
        requested_path = context.project_root / requested_path
    resolved_path = requested_path.resolve()
    try:
        resolved_path.relative_to(context.project_root)
    except ValueError:
        return (None, f"错误：只能{action}当前项目目录里的文件。")
    return (resolved_path, None)


def is_sensitive_file(file_path):
    name = file_path.name.lower()
    return name.startswith(".env") or name in config.SENSITIVE_FILE_NAMES


def read_file(path, tool_context=None):
    file_path, error = resolve_project_path(path, "读取", tool_context)
    if error:
        return error
    if is_sensitive_file(file_path):
        return "错误：不允许读取 .env、api.txt 这类敏感文件。"
    if not file_path.exists():
        return f"错误：文件不存在：{path}"
    if not file_path.is_file():
        return f"错误：这不是文件：{path}"
    if file_path.stat().st_size > config.MAX_FILE_BYTES:
        return f"错误：文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。"
    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "错误：当前只支持读取 UTF-8 文本文件。"
    except OSError as exc:
        return f"错误：读取文件失败：{exc}"


def write_file(path, content, tool_context=None):
    context = tool_context or ToolContext.default()
    file_path, error = resolve_project_path(path, "写入", context)
    if error:
        return error
    if is_sensitive_file(file_path):
        return "错误：不允许写入 .env、api.txt 这类敏感文件。"
    old_content = ""
    file_existed = file_path.exists()
    if file_existed:
        if not file_path.is_file():
            return f"错误：这不是文件：{path}"
        if file_path.stat().st_size > config.MAX_FILE_BYTES:
            return f"错误：文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。"
        try:
            old_content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return "错误：当前只支持写入 UTF-8 文本文件。"
        except OSError as exc:
            return f"错误：读取旧文件失败：{exc}"
        backup_path = file_path.with_suffix(file_path.suffix + ".bak")
        try:
            backup_path.write_text(old_content, encoding="utf-8")
        except OSError as exc:
            return f"错误：创建备份失败：{exc}"
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
    except OSError as exc:
        return f"错误：写入文件失败：{exc}"
    new_content = content
    old_lines = old_content.splitlines()
    new_lines = new_content.splitlines()
    summary = [
        f"写入成功：{path}",
        f"写入前行数：{len(old_lines)}",
        f"写入后行数：{len(new_lines)}",
    ]
    if file_existed:
        summary.append(f"已创建备份：{backup_path.relative_to(context.project_root)}")
    else:
        summary.append("这是新文件，没有旧文件备份。")
    if old_content == new_content:
        summary.append("文件内容没有变化。")
        return "\n".join(summary)
    summary.append("文件内容已变化。")
    diff_lines = difflib.unified_diff(
        old_content.splitlines(),
        new_content.splitlines(),
        fromfile=f"{path} (before)",
        tofile=f"{path} (after)",
        lineterm="",
    )
    summary.append("差异：")
    summary.extend(diff_lines)
    return "\n".join(summary)


def replace_text(path, old_text, new_text, tool_context=None):
    context = tool_context or ToolContext.default()
    file_path, error = resolve_project_path(path, "修改", context)
    if error:
        return error
    if is_sensitive_file(file_path):
        return "错误：不允许修改 .env、api.txt 这类敏感文件。"
    if not old_text:
        return "错误：old_text 不能为空。"
    if old_text == new_text:
        return "错误：old_text 和 new_text 相同，不需要修改。"
    if not file_path.exists():
        return f"错误：文件不存在：{path}"
    if not file_path.is_file():
        return f"错误：这不是文件：{path}"
    if file_path.stat().st_size > config.MAX_FILE_BYTES:
        return f"错误：文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。"
    try:
        old_content = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return "错误：当前只支持修改 UTF-8 文本文件。"
    except OSError as exc:
        return f"错误：读取旧文件失败：{exc}"
    match_count = old_content.count(old_text)
    if match_count == 0:
        return "错误：没有找到 old_text，文件未修改。"
    if match_count > 1:
        return (
            f"错误：old_text 找到 {match_count} 次，无法确定唯一修改位置，文件未修改。"
        )
    new_content = old_content.replace(old_text, new_text, 1)
    if len(new_content.encode("utf-8")) > config.MAX_FILE_BYTES:
        return f"错误：修改后的文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。"
    backup_path = file_path.with_suffix(file_path.suffix + ".bak")
    try:
        backup_path.write_text(old_content, encoding="utf-8")
    except OSError as exc:
        return f"错误：创建备份失败：{exc}"
    try:
        file_path.write_text(new_content, encoding="utf-8")
    except OSError as exc:
        return f"错误：写入文件失败：{exc}"
    diff_lines = difflib.unified_diff(
        old_content.splitlines(),
        new_content.splitlines(),
        fromfile=f"{path} (before)",
        tofile=f"{path} (after)",
        lineterm="",
    )
    summary = [
        f"替换成功：{path}",
        "匹配次数：1",
        f"已创建备份：{backup_path.relative_to(context.project_root)}",
        "差异：",
    ]
    summary.extend(diff_lines)
    return "\n".join(summary)


def split_command(command):
    try:
        parts = shlex.split(command, posix=False)
    except ValueError as exc:
        return (None, f"错误：命令解析失败：{exc}")
    cleaned_parts = []
    for part in parts:
        cleaned_parts.append(part.strip("\"'"))
    if not cleaned_parts:
        return (None, "错误：命令不能为空。")
    return (cleaned_parts, None)


def is_allowed_command(parts):
    if any((part in config.UNSAFE_COMMAND_TOKENS for part in parts)):
        return (
            False,
            "错误：命令里不允许使用 &&、||、;、|、>、< 这类 shell 连接或重定向符号。",
        )
    executable = Path(parts[0]).name.lower()
    if executable in {"python", "python.exe"}:
        if len(parts) == 2 and parts[1] == "--version":
            return (True, None)
        if len(parts) >= 3 and parts[1] == "-m" and (parts[2] == "py_compile"):
            return (True, None)
        if len(parts) >= 2 and parts[1].replace("\\", "/").startswith("prototype/"):
            return (True, None)
        return (
            False,
            "错误：python 当前只允许 --version、-m py_compile 或运行 prototype/ 下的脚本。",
        )
    if executable in {"pytest", "pytest.exe"}:
        return (True, None)
    if executable in {"git", "git.exe"} and len(parts) >= 2 and (parts[1] == "diff"):
        return (True, None)
    return (False, "错误：当前只允许 python、pytest、git diff 这几类命令。")


def run_command(command, tool_context=None):
    context = tool_context or ToolContext.default()
    parts, error = split_command(command)
    if error:
        return error
    allowed, error = is_allowed_command(parts)
    if not allowed:
        return error
    if Path(parts[0]).name.lower() in {"python", "python.exe"}:
        parts[0] = sys.executable
    try:
        completed = subprocess.run(
            parts,
            cwd=context.project_root,
            capture_output=True,
            text=True,
            timeout=config.COMMAND_TIMEOUT_SECONDS,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return f"错误：命令超时，当前限制是 {config.COMMAND_TIMEOUT_SECONDS} 秒。"
    except OSError as exc:
        return f"错误：运行命令失败：{exc}"
    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    return "\n".join(
        [
            f"命令：{command}",
            f"exit code：{completed.returncode}",
            "stdout：",
            stdout if stdout else "(空)",
            "stderr：",
            stderr if stderr else "(空)",
        ]
    )


def iter_project_files(tool_context=None):
    context = tool_context or ToolContext.default()
    for dirpath, dirnames, filenames in os.walk(context.project_root):
        current_dir = Path(dirpath)
        safe_dirnames = []
        for dirname in dirnames:
            directory = current_dir / dirname
            if dirname in config.IGNORED_DIRS or directory.is_symlink():
                continue
            try:
                directory.resolve().relative_to(context.project_root)
            except (OSError, ValueError):
                continue
            safe_dirnames.append(dirname)
        dirnames[:] = safe_dirnames

        for filename in filenames:
            file_path = current_dir / filename
            if file_path.is_symlink() or is_sensitive_file(file_path):
                continue
            try:
                resolved_path = file_path.resolve()
                resolved_path.relative_to(context.project_root)
            except (OSError, ValueError):
                continue
            if resolved_path.is_file() and not is_sensitive_file(resolved_path):
                yield resolved_path


def list_files(tool_context=None):
    context = tool_context or ToolContext.default()
    paths = []
    for file_path in iter_project_files(context):
        relative_path = file_path.relative_to(context.project_root)
        paths.append(str(relative_path).replace("\\", "/"))
    if not paths:
        return "没有找到文件。"
    return "\n".join(sorted(paths))


def search_text(keyword, tool_context=None):
    context = tool_context or ToolContext.default()
    if not keyword:
        return "错误：搜索关键词不能为空。"
    results = []
    for file_path in iter_project_files(context):
        try:
            with file_path.open("r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):
                    if keyword in line:
                        relative_path = file_path.relative_to(context.project_root)
                        display_path = str(relative_path).replace("\\", "/")
                        results.append(f"{display_path}:{line_number}: {line.strip()}")
                        if len(results) >= config.MAX_SEARCH_RESULTS:
                            results.append(
                                f"结果太多，已限制为前 {config.MAX_SEARCH_RESULTS} 条。"
                            )
                            return "\n".join(results)
        except (UnicodeDecodeError, OSError):
            continue
    if not results:
        return f"没有找到关键词：{keyword}"
    return "\n".join(results)


def dispatch_tool(tool_name, arguments, tool_context=None):
    if tool_name == "list_files":
        return list_files(tool_context)
    if tool_name == "read_file":
        path = arguments.get("path")
        if not path:
            return "错误：read_file 需要 path 参数。"
        return read_file(path, tool_context)
    if tool_name == "search_text":
        keyword = arguments.get("keyword")
        if not keyword:
            return "错误：search_text 需要 keyword 参数。"
        return search_text(keyword, tool_context)
    if tool_name == "write_file":
        path = arguments.get("path")
        content = arguments.get("content")
        if not path:
            return "错误：write_file 需要 path 参数。"
        if content is None:
            return "错误：write_file 需要 content 参数。"
        return write_file(path, content, tool_context)
    if tool_name == "replace_text":
        path = arguments.get("path")
        old_text = arguments.get("old_text")
        new_text = arguments.get("new_text")
        if not path:
            return "错误：replace_text 需要 path 参数。"
        if old_text is None:
            return "错误：replace_text 需要 old_text 参数。"
        if new_text is None:
            return "错误：replace_text 需要 new_text 参数。"
        return replace_text(path, old_text, new_text, tool_context)
    if tool_name == "run_command":
        command = arguments.get("command")
        if not command:
            return "错误：run_command 需要 command 参数。"
        return run_command(command, tool_context)
    return f"错误：未知工具：{tool_name}"


def run_tool_call(tool_call, tool_context=None):
    tool_name = tool_call.get("name")
    arguments = tool_call.get("arguments", {})
    if not tool_name:
        return "错误：tool call 缺少 name。"
    if not isinstance(arguments, dict):
        return "错误：tool call 的 arguments 必须是对象。"
    return dispatch_tool(tool_name, arguments, tool_context)


def build_tool_result(tool_call, tool_context=None):
    return {
        "tool_call": tool_call,
        "result": run_tool_call(tool_call, tool_context),
    }


def build_tool_history(tool_call, tool_context=None):
    tool_result = build_tool_result(tool_call, tool_context)
    return [
        {"role": "user", "content": "请根据项目文件回答我的问题。"},
        {"role": "assistant", "tool_call": tool_call},
        {
            "role": "tool",
            "name": tool_call.get("name", ""),
            "content": tool_result["result"],
        },
    ]


def to_chat_tools():
    tools = []
    for schema in TOOL_SCHEMAS:
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": schema["name"],
                    "description": schema["description"],
                    "parameters": schema["parameters"],
                },
            }
        )
    return tools


def parse_tool_call_arguments(raw_arguments):
    if not raw_arguments:
        return {}
    try:
        return json.loads(raw_arguments)
    except json.JSONDecodeError:
        return {}
