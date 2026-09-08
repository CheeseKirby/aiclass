# Equation 开发资料

`class/` 保存 Equation 的架构决策、开发路线、阶段记录和历史资料。可运行产品代码位于 `../equation/`。

## 当前状态

```text
Equation v2 基础框架：已完成
模块化与工程基线：已完成
Agent Eval 与数据闭环：已完成
当前阶段：第 13 阶段受控首版完成（推理、记忆、安全恢复与本地交付）
```

## 当前文档

| 文件 | 用途 |
|---|---|
| `ROADMAP.md` | 当前开发阶段与完成标准 |
| `docs/module-boundaries.md` | 模块职责和依赖方向 |
| `docs/cli-regression-baseline.md` | v1 CLI 兼容边界 |
| `docs/eval-baseline.md` | 第 10 阶段离线评测契约与基线 |
| `docs/learning-plan.md` | 长期技术路线和早期调研背景 |
| `notes/learning-log.md` | 阶段开发日志 |
| `docs/README.md` | 文档总导航 |

历史课程、早期方案和完整旧日志保留在 `docs/archive/` 与 `notes/archive/`，但不再作为项目主入口。

## 产品入口

```text
../README.md
../equation/README.md
../equation/prototype/
../equation/tests/
../equation/evals/
```
