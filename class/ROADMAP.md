# Equation 开发路线

> 更新日期：2026-09-03

## 当前状态

```text
[已完成] 第一季第 0–8 阶段
[已完成] Equation v1
[已完成] 第 9 阶段：模块化 v2 与 eval seed
[已完成] 第 10 阶段：Agent Eval 与数据闭环
[当前] 第 11 阶段：RAG 与信息检索
[下一里程碑] 定义检索接口并建立 RAG eval
```

第 0–8 阶段完整路线已归档到 `docs/archive/first-season-roadmap.md`。

## 第 10 阶段成果

- 将 14 个 eval case 明确分为 10 个工具契约测试和 4 个 Agent 行为测试。
- 每个 case 在独立临时工作区执行，不修改仓库文件。
- runner 不读取 `.env`、不创建模型客户端、不访问外部网络。
- 严格校验 JSONL、工具名、预期结果和所有夹具路径。
- 输出 JSON 报告、终端摘要以及稳定退出码。
- 首份 `offline-v1` baseline 为 14/14 通过。
- CI 持续执行 Black、65 项单元测试和离线 eval。

详细结果见 `docs/eval-baseline.md`。

## 第 11 阶段目标

为 Equation 增加可替换的信息检索边界，同时保持 Agent runtime 与具体向量库解耦。

### 准备任务

```text
[下一步] 定义 Document、Chunk、SearchResult 等最小数据契约。
[计划] 建立纯本地小语料和 RAG eval，先固定检索质量指标。
[计划] 实现可替换 Retriever 接口和首个轻量本地实现。
[计划] 将检索作为受控工具接入 Agent，而不是写进核心循环。
```

### 完成标准

```text
检索接口不反向依赖 Agent 或 CLI。
RAG eval 完全离线、可重复且不读取真实密钥。
检索结果包含来源和可验证引用位置。
无结果、重复结果和恶意文档内容有确定性处理。
新增能力不破坏第 10 阶段 baseline。
```

## 开发阶段总览

| 阶段 | 核心主题 | 状态 |
|---|---|---|
| 第 9 阶段 | 模块化与工程基线 | 已完成 |
| 第 10 阶段 | Agent Eval 与数据闭环 | 已完成 |
| 第 11 阶段 | RAG 与信息检索 | 当前阶段 |
| 第 12 阶段 | MCP、状态与持久执行 | 计划中 |
| 第 13 阶段 | 生产化 Agent 服务 | 计划中 |
| 第 14–16 阶段 | 模型副线、微调与项目包装 | 计划中 |

详细长期路线见 `docs/learning-plan.md`。

## 推进原则

```text
先建立评测，再增加复杂功能。
优先完成可验证纵向成果，不堆积空模块。
保持单 Agent 核心和模块单向依赖。
高风险动作必须有确定性权限检查。
每阶段保留代码、测试、评测、简短文档和开发日志。
```

## 相关入口

```text
docs/README.md                   文档总导航
docs/eval-baseline.md           第 10 阶段离线评测基线
docs/module-boundaries.md       v2 模块边界
notes/learning-log.md           当前开发日志
../equation/README.md           运行手册
```
