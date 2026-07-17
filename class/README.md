# AI Agent 课程中心

`class/` 只保存课程、学习路线、学习日志和归档资料。实践代码在 `../myclaude/`。

## 当前学习状态

```text
第一季第 0–8 阶段：已完成
当前阶段：第 9 阶段准备
当前任务：冻结 v1、建立回归清单、设计模块边界
推进方式：按照能力里程碑和完成标准推进
```

## 当前必读

| 文件 | 用途 |
|---|---|
| `ROADMAP.md` | 当前阶段、里程碑和完成标准 |
| `docs/learning-plan.md` | 第 9–16 阶段详细学习计划 |
| `notes/learning-log.md` | 当前学习状态和后续记录 |
| `docs/project-retrospective.md` | 第一季项目成果、架构和能力差距 |
| `docs/README.md` | 全部课程文档导航 |

## 目录说明

```text
class/
├─ README.md
├─ ROADMAP.md
├─ AGENTS.md
├─ docs/
│  ├─ README.md
│  ├─ learning-plan.md
│  ├─ planning-phase.md
│  ├─ project-retrospective.md
│  └─ archive/
├─ notes/
│  ├─ learning-log.md
│  └─ archive/
└─ prompts/
   └─ codex-prompts.md
```

## 学习流程

```text
阅读 ROADMAP
-> 理解当前阶段概念
-> 在 ../myclaude/ 做最小实践
-> 运行测试或 eval
-> 更新 notes/learning-log.md
```

历史资料不会删除，但不再放在当前入口中。第一季完整路线、早期课程方案和完整历史日志都可以从 `docs/README.md` 进入归档。

## 新对话启动提示词

```text
请先阅读 class/ROADMAP.md、class/docs/learning-plan.md、
class/docs/project-retrospective.md 和 class/notes/learning-log.md。
第 0–8 阶段已经完成，请按当前里程碑继续。
先解释概念和风险，再做最小实践；代码只修改 myclaude/；完成后更新学习日志。
```

## 实践项目

```text
../myclaude/README.md
../myclaude/prototype/main.py
../myclaude/tests/
```