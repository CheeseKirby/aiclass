# 当前学习路线

> 更新日期：2026-07-17

## 当前状态

```text
[已完成] 第一季第 0–8 阶段
[已完成] Mini Code Agent v1
[已完成] 项目总复盘和下一阶段路线设计
[当前] 第 9 阶段准备：模块化与工程基线
[下一里程碑] 完成模块化 v2，并建立首批 Agent eval
```

第一季完整路线已归档到：

```text
docs/archive/first-season-roadmap.md
```

## 当前里程碑

### 目标

在不改变现有 CLI 行为的前提下，为单文件原型建立清晰的模块边界和回归基线。

### 准备任务

```text
1. 冻结 Mini Code Agent v1 的外部行为。
2. 整理现有 CLI 命令和预期输出。
3. 画出 main.py 的函数依赖关系。
4. 设计 config、tools、agent、context、logging、cli 模块。
5. 建立首批 Agent eval 任务格式。
```

### 完成标准

```text
现有 37 项测试继续通过。
所有原有 CLI 命令保持可用。
模块依赖方向有文档说明。
重构过程没有降低安全边界。
至少建立 10 个 Agent eval seed。
学习日志记录设计取舍和验证结果。
```

## 第二季阶段总览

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
每个阶段都要留下代码、测试、评测、文档和学习日志。
```

## 相关入口

```text
docs/README.md                   文档总导航
docs/learning-plan.md            第二季详细计划
docs/project-retrospective.md    第一季项目复盘
notes/learning-log.md             当前学习日志
```