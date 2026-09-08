# Equation

Equation 是一个使用 Python 构建的模块化 Coding Agent。项目目标是实现一套完整、可评测、可扩展并可部署的 Agent 系统，而不是停留在一次性演示脚本。

## 当前状态

```text
版本：Equation 0.3.0
核心运行时：已完成
模块化：已完成
自动测试：217 项；本机 216 通过、1 项链接权限相关跳过（2026-09-08）
离线 eval：14/14 通过
当前里程碑：第 11–13 阶段受控首版完成；可安装、可恢复的本地 Agent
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
- 三档推理策略、持久任务预算、独立工作副本与中断恢复
- 分层记忆、带来源的项目检索、受控 MCP stdio 接入与鉴权本地服务

## 架构

新入口由 `app` 组织本地服务、持久任务运行时和 MCP 接入；任务运行时复用 Agent loop、推理预算、记忆和原生工具。模块保持单向依赖，配置集中管理，`prototype/main.py` 继续作为旧 CLI 的兼容入口。

完整依赖关系和安全边界见 [模块说明](class/docs/module-boundaries.md)。

## 仓库结构

```text
equation/                    Equation 源码、测试、eval seeds 和运行手册
class/                       架构决策、开发路线、开发日志和历史资料
README.md                    项目总览
```

## 快速开始

需要 Python 3.11 或更高版本。在仓库根目录执行：

```powershell
python -m pip install ./equation
equation doctor
```

`doctor` 不调用模型，也不需要密钥。在线运行需要额外安装在线依赖并配置进程环境；新入口不读取项目 `.env`。安装包、任务创建与恢复、记忆、MCP、本地服务和旧 CLI 的使用方式统一见 [运行手册](equation/README.md)。

## 验证

在 `equation/` 中运行：

```powershell
python -m black --check prototype tests evals
python -m unittest discover -s tests -v
python -m evals.runner
python -B -c "import ast; from pathlib import Path; [ast.parse(p.read_text(encoding='utf-8-sig'), filename=str(p)) for d in ('prototype', 'tests', 'evals') for p in Path(d).rglob('*.py')]"
```

当前基线：

```text
217 tests: 216 passed, 1 skipped locally (Windows symlink privilege; 2026-09-08)
14/14 offline eval cases passed
```

## 开发路线

Equation 采用“薄运行时、强任务能力”，优先完成编码任务闭环，不先建设通用平台。具体任务与验收以 `class/ROADMAP.md` 为准：

```text
核心 Agent runtime       已完成
模块化与回归基线         已完成
Agent Eval 与数据闭环    已完成
推理策略与受控编码闭环   首版完成（11.0–11.2，离线受控夹具）
记忆管理与项目检索       首版完成（第 12 阶段）
外部工具与完整交付       首版完成（第 13 阶段，本地可信宿主边界）
```

## 文档导航

| 文档 | 用途 |
|---|---|
| [运行手册](equation/README.md) | 唯一安装、运行、任务/记忆/MCP 与服务操作入口 |
| [开发路线](class/ROADMAP.md) | 当前阶段、里程碑与完成标准 |
| [模块边界](class/docs/module-boundaries.md) | 模块职责、依赖方向与核心模式设计 |
| [离线评测基线](class/docs/eval-baseline.md) | eval 契约、结果与复现 |
| [v1 CLI 兼容基线](class/docs/cli-regression-baseline.md) | 旧命令行行为的保护边界 |
| [开发日志](class/notes/learning-log.md) | 阶段执行记录与下一步 |
| [文档导航](class/docs/README.md) | `class/` 全部文档的阅读路径与维护规则 |

## 安全原则

- 文件操作只能位于当前任务的授权工作目录内；新入口默认使用独立副本，不自动覆盖源项目。
- `.env`、`api.txt` 等敏感文件不可通过 Agent 工具读取或修改。
- 写入已有文件前创建备份。
- `replace_text` 必须唯一匹配。
- 命令工具仅提供版本查询和单文件语法检查；具体限制见 `equation/README.md`，不视为系统级沙箱。
- 未知错误默认停止，不盲目重试有副作用操作。
- 不提交 API key、运行日志、缓存或备份文件。
