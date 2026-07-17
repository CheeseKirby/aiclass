# 给 Codex 的实践项目指令

默认使用中文回答。

这个目录只放实践项目代码。课程内容在：

```text
../class/
```

## 当前目标

逐步实现一个 mini Claude Code / mini Codex 风格的 AI coding agent。

第一版原型优先使用 Python。

## 工作规则

- 只在 `myclaude/` 中写实践项目代码。
- 不要把课程文档、学习日志、提示词模板写到这里。
- 每次只实现课程当前阶段要求的最小功能。
- 写代码前先说明为什么需要这一步。
- 修改文件前说明风险。
- 修改文件后说明如何运行和观察结果。

## 代码要求

- 保持代码短小。
- 优先可读性，不追求架构完美。
- 不要过早引入数据库、Web UI、插件系统、多 agent、复杂框架。
- 文件操作必须限制在当前项目目录。
- 命令执行必须有白名单和 timeout。
- 不要提交 `.env`、API key、缓存文件。

## 学习日志

每完成一个阶段，更新：

```text
../class/notes/learning-log.md
```

不要在 `myclaude/` 里新建单独的学习日志。

## 继续学习时

当用户说“继续”或“带我做下一步”时：

1. 先查看 `../class/ROADMAP.md`。
2. 再查看 `../class/docs/learning-plan.md` 和 `../class/notes/learning-log.md`。
3. 需要复习基础原理时再查看 `../class/docs/planning-phase.md`。
4. 确认当前阶段。
5. 如果需要代码实现，再修改本目录。
6. 完成后更新 `../class/notes/learning-log.md`。

