# Equation

Equation 是一个使用 Python 构建的模块化 Coding Agent。项目目标是实现一套完整、可评测、可扩展并可部署的 Agent 系统，而不是停留在教学 Demo 或一次性脚本。

## 当前状态

```text
版本：Equation v2
核心运行时：已完成
模块化：已完成
自动测试：65 项通过
离线 eval：14/14 通过
当前里程碑：第 11 阶段 RAG 与信息检索
```

## 核心能力

- 基于 LLM 的多轮 Agent loop
- `list_files`、`read_file`、`search_text`
- `write_file`、`replace_text`
- 受限 `run_command`
- Tool schema、tool call、tool result 与工具分发
- 项目路径隔离和敏感文件保护
- 命令白名单、危险 shell token 拒绝和 timeout
- 结构化 JSONL 运行日志
- 错误分类、恢复建议与有限重试
- 完整轮次上下文压缩
- CLI 兼容入口和离线确定性验证模式
- 隔离工作区 eval runner、严格 seed 契约和 JSON baseline

## 架构

```text
CLI
 └─ Agent loop
     ├─ Context management
     ├─ Agent logging and recovery
     └─ Tools
         └─ Configuration and security limits
```

实现保持单向依赖：

```text
cli -> agent -> context -> agent_logging -> tools -> config
```

部分上层模块会直接使用更底层模块，但底层模块不会反向依赖上层。`prototype/main.py` 仅作为 v1 兼容入口。

## 仓库结构

```text
equation/                    Equation 源码、测试、eval seeds 和运行手册
class/                       架构决策、开发路线、开发日志和历史资料
README.md                    项目总览
```

## 快速开始

```powershell
cd equation
python -m pip install -r requirements.txt
python prototype\main.py --config-status
python prototype\main.py --show-tools
```

配置 `equation/.env`：

```text
OPENAI_API_KEY=你的 API key
OPENAI_MODEL=你的模型名
OPENAI_API_STYLE=responses
```

如果使用兼容服务，可额外设置：

```text
OPENAI_BASE_URL=https://你的接口地址/v1
OPENAI_API_STYLE=chat
```

## 运行 Equation

普通聊天：

```powershell
python prototype\main.py
```

Agent 工具循环：

```powershell
python prototype\main.py --agent-chat "检查项目结构并说明主要模块"
```

显示执行轨迹：

```powershell
python prototype\main.py --agent-chat-trace "检查 prototype/agent.py 是否存在明显问题"
```

完整 CLI 和安全说明见 `equation/README.md`。

## 验证

在 `equation/` 中运行：

```powershell
python -m black --check prototype tests evals
python -m unittest discover -s tests -v
python -m evals.runner
python -m py_compile prototype\__init__.py prototype\config.py prototype\tools.py prototype\agent_logging.py prototype\context.py prototype\agent.py prototype\cli.py prototype\main.py prototype\hello.py evals\__init__.py evals\runner.py
```

当前基线：

```text
65 tests passed
14/14 offline eval cases passed
```

## 开发路线

Equation 将按以下顺序推进为完整 Agent 项目：

```text
核心 Agent runtime       已完成
模块化与回归基线         已完成
Agent Eval 与数据闭环    已完成
RAG 与信息检索           当前阶段
MCP、状态与持久执行      计划中
API、Docker 与可观测性   计划中
```

路线和架构记录：

```text
class/ROADMAP.md
class/docs/module-boundaries.md
class/docs/cli-regression-baseline.md
class/docs/eval-baseline.md
class/notes/learning-log.md
```

## 安全原则

- 文件操作只能位于 Equation 项目目录内。
- `.env`、`api.txt` 等敏感文件不可通过 Agent 工具读取或修改。
- 写入已有文件前创建备份。
- `replace_text` 必须唯一匹配。
- 命令执行使用白名单、无 shell 模式和超时限制。
- 未知错误默认停止，不盲目重试有副作用操作。
- 不提交 API key、运行日志、缓存或备份文件。
