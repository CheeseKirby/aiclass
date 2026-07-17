# AI Agent 课程中心

这里放学习课程内容，不放实践代码。实践项目代码放在：

```text
../myclaude/
```

## 当前进度（2026-07-17）

第 0–8 阶段已经完成，实践项目通过 37 项自动测试。当前不再从第 0 阶段开始，而是进入求职导向的第二季：

```text
模块化 -> Agent eval -> RAG -> MCP/持久执行 -> 生产化 -> 模型训练与后训练
```

当前学习状态：

```text
当前阶段：第 9 阶段准备
当前任务：冻结 v1 行为、建立回归清单、设计模块边界
推进方式：按照能力里程碑和完成标准推进
```

现在优先阅读：

```text
docs/project-retrospective.md
docs/next-learning-plan.md
notes/learning-log.md（最后一条）
```

## 这个课程要做什么

目标是循序渐进地理解并实现：

```text
AI coding agent = GPT 大脑 + 工具调用 + 文件操作 + 命令执行 + 安全限制 + 评测闭环
```

最终要形成三类能力证明：

```text
1. 能解释 GPT API、tool calling、agent loop、RAG、eval 和 MCP。
2. 能在 myclaude/ 里实现、测试和演进一个 mini code agent。
3. 能把过程整理成 GitHub、架构文档、实验报告、简历和面试材料。
```

## 课程文件

```text
README.md                       课程入口
ROADMAP.md                      第一季路线与完成状态
AGENTS.md                       给 Codex 的课程规则
docs/planning-phase.md          最初规划阶段说明
docs/course-outline.md          早期完整课程大纲（历史参考）
docs/course-plan.md             早期求职课程计划（历史参考）
docs/project-retrospective.md   第 0–8 阶段项目总复盘
docs/next-learning-plan.md      当前求职导向学习路线
prompts/codex-prompts.md        指挥 Codex/GPT 的提示词模板
notes/learning-log.md           学习日志
```

## 实践项目

写代码时去：

```text
../myclaude/
```

当前实践入口：

```text
../myclaude/README.md
../myclaude/prototype/main.py
../myclaude/tests/
```

## 推荐学习方式

每次只推进一个清晰目标：

```text
先读当前阶段概念
建立测试或 eval 基线
再到 myclaude/ 做最小实现
运行并比较结果
回到 notes/learning-log.md 记录过程
```

## 新对话窗口启动提示词

```text
请先阅读 class/docs/project-retrospective.md、class/docs/next-learning-plan.md、
class/ROADMAP.md 和 class/notes/learning-log.md 的最后一条。
第 0–8 阶段已经完成，请从第 9 阶段“模块化与工程基线”继续。
先解释概念和风险，再做一个最小任务；实践代码只修改 myclaude/；完成后更新学习日志。
```

## 官方资料入口

这些官方页面适合按阶段逐步查阅：

- OpenAI Function calling: https://developers.openai.com/api/docs/guides/function-calling
- OpenAI Using tools: https://developers.openai.com/api/docs/guides/tools
- OpenAI Agents SDK: https://developers.openai.com/api/docs/guides/agents
- OpenAI Evals: https://platform.openai.com/docs/guides/evals
- Anthropic Building Effective Agents: https://www.anthropic.com/research/building-effective-agents
- MCP Architecture: https://modelcontextprotocol.io/docs/learn/architecture
- OpenAI Codex CLI: https://developers.openai.com/codex/cli
- OpenAI AGENTS.md: https://developers.openai.com/codex/guides/agents-md