# Equation 开发资料

`class/` 保存 Equation 的架构决策、开发路线、阶段记录和历史资料。可运行产品代码位于 `../equation/`。

## 当前状态

```text
版本：Equation 0.3.0
阶段：第 11–13 阶段受控首版完成（受控编码闭环、分层记忆与项目检索、外部工具与本地交付）
测试：217 项（本机 216 通过、1 项 Windows 符号链接权限相关跳过）
离线 eval：14/14 通过
状态：可安装、可恢复的本地 Agent；第 14–16 阶段（真实模型实验 / 技术延伸）可选，未开始
```

## 文档入口

- **开发路线与里程碑**：`ROADMAP.md`（当前阶段与完成标准唯一入口）
- **文档导航**：`docs/README.md`（当前文档清单、推荐阅读路径与维护规则）
- **架构与职责**：`docs/module-boundaries.md`
- **评测与兼容基线**：`docs/eval-baseline.md`、`docs/cli-regression-baseline.md`
- **工程推进与评测原则**：`docs/engineering-plan.md`
- **阶段日志**：`notes/learning-log.md`

历史方案和早期资料保留在 `docs/archive/` 与 `notes/archive/`，但不再作为项目主入口。

## 产品入口

```text
../README.md
../equation/README.md
../equation/prototype/
../equation/tests/
../equation/evals/
```
