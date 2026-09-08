# Equation 开发文档导航

本目录保存当前开发文档；历史资料保留在 `../docs/archive/` 与 `../notes/archive/`。继续开发 Equation 时优先查看当前文档。

## 当前文档

| 文件 | 什么时候看 |
|---|---|
| [`../ROADMAP.md`](../ROADMAP.md) | 每次继续开发时先看，确认当前里程碑与完成标准 |
| [`engineering-plan.md`](engineering-plan.md) | 查看产品定位取舍、Agent 设计原则、评测与增量开发方法 |
| [`module-boundaries.md`](module-boundaries.md) | 查看模块职责、依赖方向与核心模式设计 |
| [`eval-baseline.md`](eval-baseline.md) | 查看离线评测契约、结果与复现方式 |
| [`cli-regression-baseline.md`](cli-regression-baseline.md) | 查看 Equation v1 CLI 的兼容边界和验证方式 |
| [`../notes/learning-log.md`](../notes/learning-log.md) | 查看阶段执行记录、验证结果与下一步 |

## 历史归档

历史资料只用于复盘，不作为当前路线入口。

| 文件 | 内容 |
|---|---|
| [`archive/first-season-roadmap.md`](archive/first-season-roadmap.md) | 早期第 0–8 阶段完整路线 |
| [`archive/course-outline.md`](archive/course-outline.md) | 早期 13 阶段方案大纲 |
| [`archive/course-plan.md`](archive/course-plan.md) | 早期方向方案 |
| [`../notes/archive/learning-log-2026-07.md`](../notes/archive/learning-log-2026-07.md) | 早期阶段记录与过程资料 |

## 推荐阅读路径

### 继续当前开发

```text
../ROADMAP.md
-> engineering-plan.md
-> eval-baseline.md
-> ../notes/learning-log.md
-> ../../equation/README.md
```

### 快速了解项目

```text
../../equation/README.md
-> ../../equation/prototype/README.md
-> ../ROADMAP.md
```

### 回顾早期阶段

```text
archive/first-season-roadmap.md
-> ../notes/archive/learning-log-2026-07.md
```

## 文档维护规则

```text
权威当前状态只写在 `../ROADMAP.md` 和 `../notes/learning-log.md`。
工程推进与评测原则只写在 `engineering-plan.md`。
实践运行命令只写在 `../../equation/README.md`。
`../../equation/prototype/README.md` 只解释代码目录，不重复运行手册。
完成的长篇阶段资料移入 archive/，不删除历史。历史快照中的旧指标不得作为当前状态引用。
```
