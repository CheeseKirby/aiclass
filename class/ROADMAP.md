# Equation 开发路线

> 更新日期：2026-09-03

## 当前状态

```text
[已完成] 第一季第 0–8 阶段
[已完成] Equation v1
[已完成] 项目总复盘和下一阶段路线设计
[已完成] 第 9 阶段：模块化 v2 与 10 个 Agent eval seed
[当前] 第 10 阶段：Agent Eval 与数据闭环
[下一里程碑] 建立 eval runner 和首份 baseline 报告
```

第 0–8 阶段完整路线已归档到：

```text
docs/archive/first-season-roadmap.md
```

## 当前里程碑

### 目标

在隔离工作区中执行首批 eval seed，记录可重复的通过标准和 baseline。

### 准备任务

```text
[已完成] 将 55 个实现函数拆分到六个单向依赖模块。
[已完成] 保留 v1 CLI 和导入兼容入口。
[已完成] 建立 10 个 Agent eval seed 及格式校验。
[下一步] 实现最小 eval runner，并生成 baseline 报告。
```

### 完成标准

```text
runner 能加载并校验全部 seed。
每个任务在临时工作区执行，不修改仓库文件。
离线评测不访问网络或真实密钥。
输出机器可读结果和简短 baseline 汇总。
全部现有回归测试继续通过。
```

## 开发阶段总览

| 阶段 | 核心主题 | 主要交付物 |
|---|---|---|
| 第 9 阶段 | 模块化与工程基线 | 模块化 v2、回归清单、架构说明 |
| 第 10 阶段 | Agent Eval 与数据闭环 | 任务集、评测 runner、baseline 报告 |
| 第 11 阶段 | RAG 与信息检索 | Hybrid Retrieval、Rerank、RAG Eval |
| 第 12 阶段 | MCP、状态与持久执行 | MCP Server、checkpoint、人工确认 |
| 第 13 阶段 | 生产化 Agent 服务 | API、Docker、观测和安全测试 |
| 第 14 阶段 | 模型算法基础副线 | PyTorch Mini Transformer 项目 |
| 第 15 阶段 | 微调与 Agentic 数据 | LoRA/SFT、偏好或 grader 实验 |
| 第 16 阶段 | 求职包装与面试 | 项目报告、简历材料和面试题 |

详细内容见：

```text
docs/learning-plan.md
```

## 推进原则

```text
先建立评测，再增加复杂功能。
先做好单 Agent，再判断是否需要多 Agent。
先保持行为兼容，再逐步重构。
高风险动作必须有确定性权限检查。
每个阶段都要留下代码、测试、评测、文档和开发日志。
```

## 相关入口

```text
docs/README.md                   文档总导航
docs/learning-plan.md            详细开发计划
docs/module-boundaries.md        v2 模块边界和迁移顺序
docs/project-retrospective.md    第 0–8 阶段历史复盘
notes/learning-log.md             当前开发日志
```