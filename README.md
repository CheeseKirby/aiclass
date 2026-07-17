# AI Agent 学习工作区

这个工作区分成两个主要目录：

```text
class/     学习课程内容
myclaude/  学习实践项目
```

## 当前状态（2026-07-17）

第一季第 0–8 阶段已经完成。当前实践项目已具备文件工具、受限命令、真实 agent loop、结构化日志、错误恢复、有限重试和上下文压缩，并有 37 项自动测试。

现在的主入口是：

```text
class/docs/project-retrospective.md   八阶段总复盘
class/docs/next-learning-plan.md      面向求职的下一阶段路线
myclaude/README.md                    实践运行手册
```

下一阶段从“模块化与工程基线”开始，随后进入 Agent eval、RAG、MCP、生产化和模型算法基础。

## class：课程内容

`class/` 用来放学习路线、课程文档、提示词、学习日志和求职材料。

优先阅读：

```text
class/docs/project-retrospective.md
class/docs/next-learning-plan.md
class/notes/learning-log.md（最后一条）
```

## myclaude：实践项目

`myclaude/` 用来放真正动手写的 mini Claude / mini Codex 原型代码。

当前实践入口：

```text
myclaude/README.md
myclaude/prototype/main.py
myclaude/tests/
```

## 推荐使用方式

学习时先看 `class/`：

```text
先理解概念和本阶段目标
再到 myclaude/ 里实现和运行
用测试或 eval 观察结果
最后更新 class/notes/learning-log.md
```

以后说“继续”时，Codex 应该先看：

```text
class/ROADMAP.md
class/docs/project-retrospective.md
class/docs/next-learning-plan.md
class/notes/learning-log.md
```

然后只在需要实践代码时进入：

```text
myclaude/
```

## GitHub 同步

这个工作区后续同步到：

```text
https://github.com/CheeseKirby/miniagent
```

同步前先检查：

```powershell
git status
```

注意不要提交 `.env`、API key、缓存文件和无关大文件。