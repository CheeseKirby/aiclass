"""Project-scoped tools and tool-protocol helpers."""

import difflib
import hashlib
import re
import tempfile
import json
import os
import shlex
import stat
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path, PureWindowsPath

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
                    "description": "仅支持 python --version 或 python -m py_compile <项目内单个 .py 文件>；后者只检查语法，不执行、不写缓存。",
                }
            },
            "required": ["command"],
            "additionalProperties": False,
        },
    },
]


for _schema in TOOL_SCHEMAS:
    if _schema["name"] in {"write_file", "replace_text"}:
        _schema["parameters"]["properties"]["expected_version"] = {
            "type": "string",
            "description": "read_file 返回的字节 SHA-256；新建文件使用 missing。冲突后重新读取，不盲目重试。",
        }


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


@dataclass(frozen=True)
class ToolResult:
    """Native outcome; text is presentation, never a control signal."""

    text: str
    status: str = "ok"
    error_code: str | None = None
    effects: str = "none"  # none, applied, unknown (includes backup changes)
    evidence: dict = field(default_factory=dict)
    recovery: str = "ok"

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)


def _tool_error(code, text, *, effects="none", evidence=None, stop=False):
    return ToolResult(
        text,
        "error",
        code,
        effects,
        evidence or {},
        "stop" if stop or effects == "unknown" else "replan",
    )


def _file_version(data):
    return "missing" if data is None else hashlib.sha256(data).hexdigest()


def _checked_file_path(path, action, context):
    """Reject redirects and sensitive path components, including backup paths."""
    try:
        requested = Path(path)
        if not requested.is_absolute():
            requested = context.project_root / requested
        relative = requested.relative_to(context.project_root)
        if ".." in relative.parts:
            return None, _tool_error(
                "path_denied", f"错误：只能{action}当前项目目录里的文件。", stop=True
            )
        target = context.project_root
        for part in relative.parts:
            if (
                ":" in part
                or part.endswith((" ", "."))
                or PureWindowsPath(part).is_reserved()
                or part.lower() in config.IGNORED_DIRS
                or is_sensitive_file(Path(part))
            ):
                return None, _tool_error(
                    "path_denied", f"错误：不允许{action}敏感文件或该路径。", stop=True
                )
            target = target / part
            if target.is_symlink() or target.resolve() != target:
                return None, _tool_error(
                    "path_denied", f"错误：不允许{action}链接或重定向路径。", stop=True
                )
        return target, None
    except (OSError, ValueError, RuntimeError):
        return None, _tool_error(
            "path_denied", f"错误：只能{action}当前项目目录里的文件。", stop=True
        )


def _load_file(path, *, missing_ok=False):
    try:
        if not path.exists():
            if missing_ok:
                return None, None
            return None, _tool_error(
                "not_found",
                f"错误：文件不存在：{path.name}",
                evidence={"version": "missing"},
            )
        if not path.is_file():
            return None, _tool_error("not_file", f"错误：这不是文件：{path.name}")
        with path.open("rb") as handle:
            data = handle.read(config.MAX_FILE_BYTES + 1)
        if len(data) > config.MAX_FILE_BYTES:
            return None, _tool_error(
                "file_too_large",
                f"错误：文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。",
            )
        data.decode("utf-8")
        return data, None
    except UnicodeDecodeError:
        return None, _tool_error(
            "invalid_encoding", "错误：当前只支持读取或修改 UTF-8 文本文件。"
        )
    except PermissionError:
        return None, _tool_error(
            "permission_denied", "错误：没有读取该文件的权限。", stop=True
        )
    except OSError as exc:
        return None, _tool_error(
            "io_error", f"错误：读取文件失败：{config.safe_error_text(exc)}"
        )


def _decode_text(data):
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def _read_file_result(path, tool_context=None):
    context = tool_context or ToolContext.default()
    target, error = _checked_file_path(path, "读取", context)
    if error:
        return error
    data, error = _load_file(target)
    if error:
        return error
    return ToolResult(
        _decode_text(data),
        evidence={
            "path": target.relative_to(context.project_root).as_posix(),
            "version": _file_version(data),
        },
    )


def _atomic_write(target, data):
    """Replace a complete file; not an atomic compare-and-swap with other writers."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent, prefix=".equation-", delete=False
        ) as handle:
            temporary = Path(handle.name)
            handle.write(data)
        if target.exists():
            os.chmod(temporary, stat.S_IMODE(target.stat().st_mode))
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _edit_file_result(
    path,
    content=None,
    *,
    old_text=None,
    new_text=None,
    expected_version=None,
    tool_context=None,
):
    context = tool_context or ToolContext.default()
    replacing = old_text is not None
    target, error = _checked_file_path(path, "修改" if replacing else "写入", context)
    if error:
        return error
    if replacing and not old_text:
        return _tool_error("invalid_arguments", "错误：old_text 不能为空。")
    if replacing and old_text == new_text:
        return _tool_error(
            "invalid_arguments", "错误：old_text 和 new_text 相同，不需要修改。"
        )
    before, error = _load_file(target, missing_ok=not replacing)
    if error:
        return error
    version = _file_version(before)
    if expected_version is not None and expected_version != version:
        return _tool_error(
            "version_conflict",
            "错误：文件版本已变化，请重新读取后再修改；文件未修改。",
            evidence={"version": version},
        )
    old_content = "" if before is None else _decode_text(before)
    if replacing:
        count = old_content.count(old_text)
        if count != 1:
            text = (
                "错误：没有找到 old_text，文件未修改。"
                if count == 0
                else f"错误：找到 {count} 次 old_text，必须唯一匹配；文件未修改。"
            )
            return _tool_error(
                "match_conflict",
                text,
                evidence={"version": version, "match_count": count},
            )
        content = old_content.replace(old_text, new_text, 1)
    try:
        after = content.encode("utf-8")
    except UnicodeEncodeError:
        return _tool_error("invalid_encoding", "错误：内容必须是有效 UTF-8 文本。")
    if len(after) > config.MAX_FILE_BYTES:
        return _tool_error(
            "file_too_large",
            f"错误：修改后的文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。",
        )
    backup = target.with_suffix(target.suffix + ".bak")
    if before is not None:
        _, error = _checked_file_path(str(backup), "写入", context)
        if error:
            return error
        if backup.exists() and not backup.is_file():
            return _tool_error("not_file", "错误：备份路径不是普通文件。")
    # Recheck after preparation, before any write. Concurrent hostile filesystem
    # replacement still requires OS isolation/locking; this is optimistic checking.
    current, error = _load_file(target, missing_ok=True)
    if error:
        return error
    if _file_version(current) != version:
        return _tool_error(
            "version_conflict", "错误：文件版本已变化，请重新读取后再修改；文件未修改。"
        )
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        if before is not None:
            _atomic_write(backup, before)
        _atomic_write(target, after)
    except OSError as exc:
        return _tool_error(
            "write_unknown",
            f"错误：写入未能确认完成，请重新观察文件和备份：{config.safe_error_text(exc)}",
            effects="unknown",
        )
    summary = (
        [f"替换成功：{path}", "匹配次数：1"]
        if replacing
        else [
            f"写入成功：{path}",
            f"写入前行数：{len(old_content.splitlines())}",
            f"写入后行数：{len(content.splitlines())}",
        ]
    )
    summary.append(
        f"已创建备份：{backup.relative_to(context.project_root)}"
        if before is not None
        else "这是新文件，没有旧文件备份。"
    )
    if not replacing:
        summary.append(
            "文件内容没有变化。" if old_content == content else "文件内容已变化。"
        )
    if old_content != content:
        summary.append("差异：")
        summary.extend(
            difflib.unified_diff(
                old_content.splitlines(),
                content.splitlines(),
                fromfile=f"{path} (before)",
                tofile=f"{path} (after)",
                lineterm="",
            )
        )
    return ToolResult(
        "\n".join(summary),
        effects="applied",
        evidence={
            "path": target.relative_to(context.project_root).as_posix(),
            "before_version": version,
            "version": _file_version(after),
        },
    )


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
    return _read_file_result(path, tool_context).text


def write_file(path, content, tool_context=None, *, expected_version=None):
    return _edit_file_result(
        path, content, expected_version=expected_version, tool_context=tool_context
    ).text


def replace_text(path, old_text, new_text, tool_context=None, *, expected_version=None):
    return _edit_file_result(
        path,
        old_text=old_text,
        new_text=new_text,
        expected_version=expected_version,
        tool_context=tool_context,
    ).text


def split_command(command):
    if not isinstance(command, str) or not command.strip():
        return (None, "错误：命令必须是非空字符串。")
    if any(ord(char) < 32 or ord(char) == 127 for char in command):
        return (None, "错误：命令里不允许使用控制字符。")
    try:
        parts = shlex.split(command, posix=False)
    except ValueError as exc:
        return (None, f"错误：命令解析失败：{exc}")
    cleaned_parts = []
    for part in parts:
        if len(part) >= 2 and part[0] == part[-1] and part[0] in "\"'":
            part = part[1:-1]
        if not part or any(char in part for char in "\"'"):
            return (None, "错误：命令解析失败：不允许空参数或嵌入引号。")
        cleaned_parts.append(part)
    return (cleaned_parts, None)


def is_allowed_command(parts):
    """Validate syntax only; run_command also checks the source path and size."""
    if not parts or not all(isinstance(part, str) for part in parts):
        return (False, "错误：不允许空命令或非字符串参数。")
    if any(part in config.UNSAFE_COMMAND_TOKENS for part in parts):
        return (False, "错误：命令里不允许使用 shell 连接或重定向符号。")
    # Never resolve model-supplied executable paths or search PATH/cwd.
    if parts[0] in {"python", "python.exe"}:
        if parts[1:] == ["--version"]:
            return (True, None)
        if len(parts) == 4 and parts[1:3] == ["-m", "py_compile"]:
            return (True, None)
    return (
        False,
        "错误：当前只允许 python --version 或 python -m py_compile <单个项目 .py 文件>；"
        "不允许执行脚本、pytest 或 Git 命令。",
    )


def _read_command_source(path, tool_context):
    """Read bounded source data; never pass a workspace path to Python to execute."""
    normalized = path.replace("\\", "/")
    components = normalized.split("/")
    if (
        PureWindowsPath(path).drive
        or not normalized.endswith(".py")
        or any(
            part in {"", ".", ".."}
            or part.startswith("-")
            or part.endswith((" ", "."))
            or ":" in part
            or PureWindowsPath(part).is_reserved()
            or part.lower() in config.IGNORED_DIRS
            or is_sensitive_file(Path(part))
            for part in components
        )
    ):
        return (
            None,
            _tool_error(
                "path_denied",
                "错误：不允许该路径；只能检查项目内非敏感 .py 文件。",
                stop=True,
            ),
        )
    try:
        target = tool_context.project_root
        for part in components:
            target = target / part
            # Comparing resolution also rejects Windows junctions without a
            # platform-specific subprocess or an optional is_junction API.
            if target.is_symlink() or target.resolve() != target:
                return (
                    None,
                    _tool_error(
                        "path_denied",
                        "错误：不允许通过链接或重定向路径检查文件。",
                        stop=True,
                    ),
                )
        target.resolve().relative_to(tool_context.project_root)
        if not target.is_file():
            return (
                None,
                _tool_error("source_unavailable", "错误：文件不存在或不是普通文件。"),
            )
        with target.open("rb") as source:
            data = source.read(config.MAX_FILE_BYTES + 1)
        if len(data) > config.MAX_FILE_BYTES:
            return (
                None,
                _tool_error(
                    "file_too_large",
                    f"错误：文件太大，当前限制是 {config.MAX_FILE_BYTES} 字节。",
                ),
            )
        return (data, None)
    except (OSError, ValueError, RuntimeError):
        return (
            None,
            _tool_error(
                "path_denied", "错误：不允许访问该文件或路径无法安全解析。", stop=True
            ),
        )


def _run_command_result(command, tool_context=None):
    context = tool_context or ToolContext.default()
    parts, error = split_command(command)
    if error:
        return _tool_error("command_denied", error, stop=True)
    allowed, error = is_allowed_command(parts)
    if not allowed:
        return _tool_error("command_denied", error, stop=True)
    argv = [sys.executable, "-I", "-S", "-X", "utf8"]
    source = b""
    if parts[1:] == ["--version"]:
        argv.append("--version")
    else:
        source, error = _read_command_source(parts[3], context)
        if error:
            return error
        # Keep the legacy spelling, but compile bytes without executing code,
        # importing project modules, or creating pyc files. -c is fixed code,
        # never a command supplied by the model.
        argv.extend(
            [
                "-c",
                "import sys; compile(sys.stdin.buffer.read(), sys.argv[1], 'exec')",
                parts[3],
            ]
        )
    try:
        completed = subprocess.run(
            argv,
            cwd=context.project_root,
            input=source,
            capture_output=True,
            env={},
            timeout=config.COMMAND_TIMEOUT_SECONDS,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return _tool_error(
            "command_timeout",
            f"错误：命令超时，当前限制是 {config.COMMAND_TIMEOUT_SECONDS} 秒。",
        )
    except OSError as exc:
        return _tool_error(
            "command_failed", f"错误：运行命令失败：{config.safe_error_text(exc)}"
        )
    stdout = completed.stdout.decode("utf-8", errors="replace").strip()
    stderr = completed.stderr.decode("utf-8", errors="replace").strip()
    text = "\n".join(
        [
            f"命令：{command}",
            f"exit code：{completed.returncode}",
            "stdout：",
            stdout if stdout else "(空)",
            "stderr：",
            stderr if stderr else "(空)",
        ]
    )

    evidence = {
        "exit_code": completed.returncode,
        "check": "version" if parts[1:] == ["--version"] else "syntax",
    }
    if evidence["check"] == "syntax":
        evidence.update(path=parts[3], version=_file_version(source))
    if completed.returncode:
        return _tool_error("command_failed", text, evidence=evidence)
    return ToolResult(text, evidence=evidence)


def run_command(command, tool_context=None):
    return _run_command_result(command, tool_context).text


def iter_project_files(tool_context=None):
    context = tool_context or ToolContext.default()
    for dirpath, dirnames, filenames in os.walk(context.project_root):
        current_dir = Path(dirpath)
        safe_dirnames = []
        for dirname in dirnames:
            directory = current_dir / dirname
            if (
                dirname.lower() in config.IGNORED_DIRS
                or is_sensitive_file(directory)
                or directory.is_symlink()
            ):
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


def execute_tool(tool_name, arguments, tool_context=None, *, require_version=False):
    """Validate inputs and return native results; legacy text APIs adapt this layer."""
    schema = next((item for item in TOOL_SCHEMAS if item["name"] == tool_name), None)
    if schema is None:
        return _tool_error("unknown_tool", f"错误：未知工具：{tool_name}")
    params = schema["parameters"]
    if not isinstance(arguments, dict):
        return _tool_error(
            "invalid_arguments", "错误：tool call 的 arguments 必须是对象。"
        )
    for key in params.get("required", []):
        if key not in arguments:
            return _tool_error(
                "invalid_arguments", f"错误：{tool_name} 需要 {key} 参数。"
            )
    if any(
        key not in params["properties"] or not isinstance(value, str)
        for key, value in arguments.items()
    ):
        return _tool_error(
            "invalid_arguments", "错误：工具参数必须是已定义的字符串字段。"
        )
    if any(
        not arguments[key] for key in ("path", "keyword", "command") if key in arguments
    ):
        return _tool_error(
            "invalid_arguments", "错误：路径、搜索关键词或命令不能为空。"
        )
    version = arguments.get("expected_version")
    if (
        version is not None
        and version != "missing"
        and not re.fullmatch(r"[0-9a-f]{64}", version)
    ):
        return _tool_error(
            "invalid_arguments",
            "错误：expected_version 必须是读取返回的 SHA-256 或 missing。",
        )
    if tool_name in {"write_file", "replace_text"}:
        if require_version and version is None:
            return _tool_error(
                "version_required",
                "错误：修改需要 expected_version；请先读取文件，新建文件使用 missing。",
            )
        return _edit_file_result(**arguments, tool_context=tool_context)
    if tool_name == "read_file":
        return _read_file_result(arguments["path"], tool_context)
    if tool_name == "run_command":
        return _run_command_result(arguments["command"], tool_context)
    if tool_name == "list_files":
        return ToolResult(list_files(tool_context))
    return ToolResult(search_text(arguments["keyword"], tool_context))


def dispatch_tool(tool_name, arguments, tool_context=None):
    return execute_tool(tool_name, arguments, tool_context).text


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
                    "parameters": {
                        **schema["parameters"],
                        "required": schema["parameters"].get("required", [])
                        + (
                            ["expected_version"]
                            if schema["name"] in {"write_file", "replace_text"}
                            else []
                        ),
                    },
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
