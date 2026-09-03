# Equation 八阶段项目总复盘

> **历史快照：** 本文记录 2026-07-17 完成第 0–8 阶段时的状态，其中单文件规模和测试数量等指标已被后续版本取代。当前状态以仓库根目录 `README.md` 和 `class/ROADMAP.md` 为准。

> 复盘日期：2026-07-17
>
> 第一阶段学习路线（第 0–8 阶段）已经完成。本文件用于回答三个问题：做成了什么、证明了什么、下一步缺什么。

## 1. 项目一句话说明

这是一个从零实现的 Python 命令行 Equation：模型负责判断下一步，Python 程序负责安全地读取、搜索、修改文件和执行受限命令，并把工具结果继续交回模型，形成可观察、可测试、可恢复的 agent loop。

## 2. 当前可验证状态

| 项目 | 当前状态 |
|---|---|
| 主要实现 | `equation/prototype/main.py` |
| 代码规模 | 约 1600 行单文件教学原型 |
| 自动测试 | 37 项测试通过 |
| 工具 | `list_files`、`read_file`、`search_text`、`write_file`、`replace_text`、`run_command` |
| Agent 入口 | Equation 离线模式、真实 Chat Completions tool calling、可打印 trace 的 agent loop |
| 安全机制 | 项目目录限制、敏感文件拒绝、命令白名单、危险 shell token 拒绝、timeout、最大轮数 |
| 可靠性机制 | 结构化 JSONL 日志、错误分类、有限 API 重试、上下文压缩 |
| API 兼容 | OpenAI Responses API 普通聊天；Chat Completions tools Agent；支持兼容中转配置 |

验证命令：

```powershell
cd ..\equation
python -m unittest discover -s tests -v
python -m py_compile prototype\main.py prototype\hello.py
python prototype\main.py --config-status
```

## 3. 第 0–8 阶段能力地图

| 阶段 | 学到的核心概念 | 项目证据 |
|---|---|---|
| 第 0 阶段 | GPT 是决策大脑，工具是手和眼睛 | `class/docs/planning-phase.md` 与学习日志中的概念复述 |
| 第 1 阶段 | Python、命令行、API 调用 | `prototype/hello.py`、`prototype/main.py` CLI |
| 第 2 阶段 | 文件读取和路径边界 | `read_file`、敏感文件和大文件限制 |
| 第 3 阶段 | 项目检索和上下文选择 | `list_files`、`search_text`、忽略目录规则 |
| 第 4 阶段 | Tool schema、tool call、tool result | `TOOL_SCHEMAS`、工具分发和离线历史模拟 |
| 第 5 阶段 | 有副作用的文件写入 | `write_file`、`.bak`、diff；后续升级为 `replace_text` |
| 第 6 阶段 | 命令执行、安全白名单、timeout | `run_command`、`split_command`、`is_allowed_command` |
| 第 7 阶段 | Agent loop 和停止条件 | Equation 离线模式 与真实 LLM 多轮 tool loop |
| 第 8 阶段 | 安全、日志、测试、恢复、上下文 | 37 项测试、JSONL、recovery、retry、compaction |

## 4. 当前架构

```mermaid
flowchart TD
    U[用户任务] --> A[Agent loop]
    A --> L[LLM 决策]
    L -->|最终回答| U
    L -->|tool call| D[工具分发器]
    D --> R[读与搜索工具]
    D --> W[写与局部修改工具]
    D --> C[受限命令工具]
    R --> O[tool result]
    W --> O
    C --> O
    O --> E[错误分类与恢复建议]
    E --> G[trace 与 JSONL 日志]
    E --> X[上下文压缩]
    X --> A
```

核心循环不是“模型自己操作电脑”，而是：

```text
模型提出动作 -> 程序检查权限 -> 程序执行 -> 返回真实结果 -> 模型继续判断
```

## 5. 这个项目已经证明的能力

### 5.1 Agent 原理不是停留在名词层面

你已经亲手处理了 tool schema、参数解析、工具分发、tool result、对话历史、循环终止和最大轮数，而不是只会调用 Agent 框架的一行 API。

### 5.2 有基本的安全工程意识

项目区分了读操作和有副作用操作；限制目录、敏感文件和命令；对危险 shell 连接符直接拒绝；未知错误默认停止，而不是为了“自动化”盲目放权。

### 5.3 有可靠性和可观测性意识

项目不只追求“能跑”，还记录每轮工具、错误类型和恢复建议；只对适合重试的 API 临时错误做有限重试；上下文压缩保持 tool call/tool result 协议完整。

### 5.4 已经形成测试驱动的学习证据

`equation/tests/` 覆盖局部替换、日志脱敏、错误恢复、有限重试和上下文压缩。测试不是装饰，而是用来保护安全边界和回归行为。

## 6. 当前最明显的短板

| 短板 | 为什么重要 |
|---|---|
| `main.py` 仍是约 1600 行单文件 | 不利于模块边界、复用、类型检查和团队协作 |
| 缺少统一 Agent 评测集 | 只能证明函数测试通过，不能量化任务成功率、工具选择质量、成本和延迟 |
| 尚无完整 RAG | 求职常见的 embedding、hybrid retrieval、rerank、引用和检索评测还没有项目证据 |
| 尚未实现 MCP client/server | 工具协议仍是项目私有格式，缺少标准化工具接入经验 |
| 缺少生产服务形态 | 尚无 FastAPI、异步任务、持久 checkpoint、认证、Docker 和监控 |
| 模型算法基础未形成作品 | Transformer、PyTorch、训练、微调、对齐和 RL 目前不在本项目证明范围内 |
| 上下文管理仍是规则版 | 字符数不是精确 token；摘要不是语义摘要；无跨任务记忆 |

## 7. 文档和目录整理结果

课程和实践继续严格分开：

```text
class/                       当前课程入口
  ROADMAP.md
  docs/README.md
  docs/learning-plan.md
  docs/project-retrospective.md
  notes/learning-log.md
class/docs/archive/          第一季和早期课程归档
class/notes/archive/         完整历史学习日志
equation/                    可运行实践项目
  README.md
  prototype/main.py
  prototype/examples/
  tests/
```

早期课程方案和第一季完整资料已经移入 `class/docs/archive/` 与 `class/notes/archive/`。当前进度以 `class/ROADMAP.md`、`class/docs/learning-plan.md` 和 `class/notes/learning-log.md` 为准。

## 8. 项目结论

第一季目标已经完成：你能够解释并实现一个最小 coding agent 的核心循环，并为它补上初级安全、测试、日志、恢复和上下文管理。

下一季不应该继续堆零散功能，也不应该立刻上多 Agent。最有价值的升级顺序是：

```text
模块化 -> Agent eval -> RAG -> MCP/持久执行 -> 生产化 -> 模型训练与后训练
```