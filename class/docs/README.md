# Equation 开发文档导航

这个目录分成“当前文档”和“历史归档”。继续开发 Equation 时优先查看当前文档。

## 当前文档

| 文件 | 什么时候看 |
|---|---|
| `../ROADMAP.md` | 每次继续开发时先看，确认当前里程碑 |
| `learning-plan.md` | 查看产品推进原则、评测方法和早期调研背景 |
| `cli-regression-baseline.md` | 查看 Equation v1 CLI 的兼容边界和验证方式 |
| `module-boundaries.md` | 查看模块依赖、推理/记忆/工具首版边界与后续扩展 |
| `eval-baseline.md` | 查看第 10 阶段离线评测契约和结果 |
| `project-retrospective.md` | 查看第 0–8 阶段历史快照时看，不作为当前状态依据 |
| `planning-phase.md` | 需要回顾 Agent 初始设计原理时看 |
| `../notes/learning-log.md` | 查看当前状态或记录本次开发时看 |
| `../prompts/codex-prompts.md` | 需要提示词模板时看 |

## 历史归档

历史资料只用于复盘，不作为当前路线入口。

| 文件 | 内容 |
|---|---|
| `archive/first-season-roadmap.md` | 第一季第 0–8 阶段完整路线 |
| `archive/course-outline.md` | 早期 13 阶段课程大纲 |
| `archive/course-plan.md` | 早期求职课程设计 |
| `../notes/archive/learning-log-2026-07.md` | 第一季完整学习过程和阶段记录 |

## 推荐阅读路径

### 继续当前开发

```text
../ROADMAP.md
-> learning-plan.md 的当前阶段
-> eval-baseline.md
-> ../notes/learning-log.md
-> ../../equation/README.md
```

### 快速了解项目

```text
project-retrospective.md
-> ../../equation/README.md
-> ../../equation/prototype/README.md
```

### 回顾第一季

```text
archive/first-season-roadmap.md
-> ../notes/archive/learning-log-2026-07.md
```

## 文档维护规则

```text
权威当前状态只写在 `../ROADMAP.md` 和 `../notes/learning-log.md`。
详细未来路线只写在 `learning-plan.md`。
实践运行命令只写在 `../../equation/README.md`。
`../../equation/prototype/README.md` 只解释代码目录，不重复运行手册。
完成的长篇阶段资料移入 archive/，不删除历史。历史快照中的旧指标不得作为当前状态引用。
```
