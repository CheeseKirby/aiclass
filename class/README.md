# AI Agent 课程中心

这里放学习课程内容，不放实践代码。

实践项目代码放在：

```text
../myclaude/
```

## 这个课程要做什么

目标不是一开始就做完整 Claude Code，而是循序渐进地理解：

```text
AI coding agent = GPT 大脑 + 工具调用 + 文件操作 + 命令执行 + 安全限制
```

最终你要能做到：

```text
1. 解释 GPT API、tool calling、agent loop 是什么。
2. 在 myclaude/ 里写出一个 mini code agent 原型。
3. 把学习过程整理成 GitHub、文档、简历和面试材料。
```

## 课程文件

```text
README.md                 课程入口
ROADMAP.md                分阶段学习路线
AGENTS.md                 给 Codex 的课程规则
docs/planning-phase.md    规划阶段简明说明
docs/course-outline.md    课程大纲和阶段总览
docs/course-plan.md       面向求职的完整课程计划
prompts/codex-prompts.md  指挥 Codex/GPT 的提示词模板
notes/learning-log.md     学习日志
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
```

## 推荐学习方式

每次只推进一个小概念：

```text
先读 class/ 里的课程说明
再到 myclaude/ 里做一个最小实现
运行观察结果
回到 class/notes/learning-log.md 记录学习过程
```

## 第一件事

先读：

```text
docs/course-outline.md
docs/planning-phase.md
ROADMAP.md
```

然后对 Codex 说：

```text
请按 class/docs/course-outline.md、class/docs/planning-phase.md 和 class/ROADMAP.md 的第 0 阶段带我开始。
先解释我要学什么，再让我动手做一个最小版本。
如果需要写代码，请只修改 myclaude/ 里的实践项目。
```

如果你在新的对话窗口继续学习，可以直接复制 `docs/course-outline.md` 里的“新对话窗口启动提示词”。

## 官方资料入口

这些官方页面适合后面逐步查，不需要一开始全读完：

- OpenAI Function calling: https://developers.openai.com/api/docs/guides/function-calling
- OpenAI Using tools: https://developers.openai.com/api/docs/guides/tools
- OpenAI Agents SDK: https://developers.openai.com/api/docs/guides/agents
- OpenAI Codex CLI: https://developers.openai.com/codex/cli
- OpenAI AGENTS.md: https://developers.openai.com/codex/guides/agents-md
- OpenAI MCP for Codex: https://developers.openai.com/codex/mcp
