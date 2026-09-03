# Equation v2 模块边界

> 设计日期：2026-08-31
> 实施状态：已完成；当前 65 项自动测试通过。

本设计用于把 `equation/prototype/main.py` 的 55 个顶层函数逐步拆分，同时保持 [Equation v1 CLI 回归基线](cli-regression-baseline.md) 不变。

## 设计目标

- 依赖保持单向，不产生循环导入。
- `main.py` 保留为兼容入口，原有 CLI 命令继续可用。
- 每次只迁移一组函数，并运行全部回归测试。
- 不提前加入框架、插件系统或无实际代码的占位模块。

## 依赖方向

```mermaid
flowchart TD
    M[main compatibility entry] --> I[cli]
    I --> A[agent]
    I --> L[agent_logging]
    I --> T[tools]
    I --> C[config]
    A --> X[context]
    A --> L
    A --> T
    A --> C
    X --> L
    X --> T
    L --> T
    L --> C
    T --> C
```

箭头表示“调用者依赖被调用者”。下层不得反向导入上层。模块之间优先导入模块本身，而不是复制可变配置值，便于测试安全地替换项目目录和上下文限制。

## 模块职责

| 模块 | 负责内容 | 主要现有函数 |
|---|---|---|
| `config.py` | 路径、限制、环境变量、模型客户端和安全错误文本 | `clean_env_value`、`load_project_env`、`config_status`、`load_openai_client`、`safe_error_text` |
| `tools.py` | Tool Schema、文件安全、读写搜索、受限命令和工具协议 | 路径与文件工具、`split_command`、`is_allowed_command`、`run_command`、`dispatch_tool`、tool result/history 转换 |
| `agent_logging.py` | 日志脱敏、结果状态、恢复分类和 JSONL 事件 | `preview_text`、`agent_log_path`、`sanitize_tool_arguments`、`tool_result_status`、`classify_failure`、`log_agent_event` |
| `context.py` | 消息统计、完整轮次分组、摘要和压缩 | `messages_char_count`、`group_agent_rounds`、`build_context_summary`、`compact_agent_messages` |
| `agent.py` | 离线 Agent、重试、模型调用和 Agent loop | `choose_mini_agent_tool_calls`、`run_mini_agent`、`call_with_retry`、`ask_gpt_with_tools`、`ask_gpt_with_tools_trace`、`run_agent_chat`、`ask_gpt` |
| `cli.py` | 参数分发、文件协议命令、错误展示和交互循环 | `parse_tool_arguments`、四个 `run_*_file`、`show_tool_schemas`、`print_api_error`、`main` |

不使用 `logging.py` 作为文件名，避免遮蔽 Python 标准库 `logging`。

## 兼容规则

1. 新增 `prototype/__init__.py` 后，内部模块使用相对导入。
2. `prototype/main.py` 继续支持 `python prototype/main.py`，并转发到 `cli.main()`。
3. 迁移期间 `main.py` 继续导出旧测试仍在使用的名称；单元测试随后改为导入函数所属模块。
4. `tests/test_cli_regression.py` 始终通过 CLI 兼容入口验证，不依赖内部拆分方式。
5. `PROJECT_ROOT`、`ENV_FILE` 和限制值只保留一个权威来源，禁止在多个模块复制。

## 迁移顺序

```text
1. 迁移无文件副作用的纯函数和对应单元测试。
2. 迁移文件、搜索、命令和 Tool Schema。
3. 迁移日志与上下文压缩。
4. 迁移离线 Agent、重试和在线 Agent loop。
5. 最后迁移 CLI，并把 main.py 缩减为兼容入口。
```

每一步必须满足：全部自动测试通过、CLI 参数不变、路径和命令安全边界不降低、`git diff --check` 通过。

## 实施结果

- 55 个实现函数已迁移到六个职责模块，`main.py` 不再定义实现函数。
- 模块依赖和配置唯一所有权由 `tests/test_module_boundaries.py` 自动检查。
- v1 CLI 回归测试继续通过；14 个离线 eval case 位于 `equation/evals/seed_tasks.jsonl`。
