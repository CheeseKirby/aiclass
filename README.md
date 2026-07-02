# AI Agent 学习工作区

这个工作区分成两个主要目录：

```text
class/     学习课程内容
myclaude/  学习实践项目
```

## class：课程内容

`class/` 用来放学习路线、课程文档、提示词、学习日志和求职材料。

优先阅读：

```text
class/README.md
class/docs/planning-phase.md
class/docs/course-plan.md
class/ROADMAP.md
```

## myclaude：实践项目

`myclaude/` 用来放真正动手写的 mini Claude / mini Codex 原型代码。

当前实践入口：

```text
myclaude/README.md
myclaude/prototype/main.py
```

## 推荐使用方式

学习时先看 `class/`：

```text
先理解概念
再看本阶段任务
最后到 myclaude/ 里写和运行代码
```

以后说“继续”时，Codex 应该先看：

```text
class/ROADMAP.md
class/docs/planning-phase.md
class/notes/learning-log.md
```

然后只在需要实践代码时进入：

```text
myclaude/
```

## GitHub 同步

这个工作区后续同步到：

```text
https://github.com/CheeseKirby/aiclass
```

同步前先检查：

```powershell
git status
```

注意不要提交 `.env`、API key、缓存文件和无关大文件。

