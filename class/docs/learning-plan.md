# Equation 完整 Agent 开发计划

> 初始制定日期：2026-07-17；产品主线修订：2026-09-07
>
> 目标：持续完善 Equation，使其成为可评测、可扩展、可部署的完整 Agent 项目，并以可验证工程成果补齐相关模型算法能力。

## 阅读边界

产品阶段和待办唯一入口为 [ROADMAP](../ROADMAP.md)，推理/记忆/工具设计见 [模块边界](module-boundaries.md)。本文件第 4–5 节维护当前推进与评测原则，不重复阶段清单。第 1–3、6、8–9、11 节保留早期学习和职业调研背景，不构成当前产品承诺或必须完成的前置条件；外部资料未在本次文档更新中重新核实。

## 1. 先区分三类“大模型算法岗位”

### A. 大模型应用算法 / Agent 算法

常见工作：

```text
RAG、Agent、tool use、工作流、上下文工程、评测、数据闭环、模型调用优化、生产落地
```

与你当前项目的距离最近，建议作为主求职方向。

### B. 大模型训练 / 后训练算法

常见工作：

```text
预训练、SFT、LoRA、DPO、RLHF/RLAIF、Agentic RL、合成数据、reward/grader、分布式训练
```

对数学、PyTorch、训练实验、论文复现和算力要求更高，建议作为并行副线逐步进入。

### C. 推理系统 / AI Infra

常见工作：

```text
推理引擎、量化、并行、显存优化、调度、GPU kernel、服务吞吐和延迟
```

这是另一条更偏系统的路线，暂不作为当前主线。

## 2. 2026-07-17 岗位需求快照

当前岗位样本反复出现以下能力组合：

```text
Python 和扎实的软件工程
机器学习 / 深度学习基础与 PyTorch
RAG：embedding、retrieval、rerank、向量库或搜索系统
Agent：任务分解、规划、工具使用、记忆、上下文、自我修复
评测：任务集、轨迹、grader、难例集、可靠性、成本和延迟
数据：清洗、标注、合成数据、反馈闭环
后训练：SFT、LoRA、DPO、RLHF/RLAIF 或 Agentic RL
工程落地：API、部署、监控、安全、稳定性
MCP / Skills / 标准化工具接入（在 Agent 应用岗位中逐渐成为加分项）
```

本快照参考了 2026-07-17 可访问的岗位样本和官方技术资料：

- OpenAI Frontier Evals & Environments：环境、grader、训练信号、RL、合成数据、工具型 Agent 和持续评测。
- 国内岗位样本：Agent 规划、工具、记忆、RAG、自修复，以及训练、推理、评测和落地。
- 国内应用岗位样本：Python、RAG、工作流、向量数据库、评估、部署和代码质量。
- OpenAI、Anthropic 与 MCP 官方资料：Agent 架构、单/多 Agent 取舍、eval、安全边界和标准化工具接入。

岗位要求会变化，所以不要背技术名词；要把每个能力变成可运行项目、实验数据和可解释的设计取舍。

## 3. Agent 设计的六条主原则

### 原则 1：不是所有问题都需要 Agent

规则稳定、路径固定的任务优先使用普通代码或 workflow。只有任务存在开放式判断、工具选择、多轮观察和动态纠错时，Agent 才真正有价值。

### 原则 2：Agent 的基本单元是 Model + Tools + Instructions

模型负责决策，工具负责读取或行动，instructions 负责目标和边界。三者任何一个定义模糊，都会让循环不可靠。

### 原则 3：先把单 Agent 做扎实，再考虑多 Agent

多 Agent 会增加通信、状态、权限、调试和评测成本。当前项目应先证明一个 Agent 能稳定完成任务，只有在提示逻辑过度复杂或工具高度冲突时再拆分。

### 原则 4：Eval 驱动开发，而不是 Demo 驱动开发

“演示成功一次”不能证明 Agent 有效。每次升级都应在固定任务集上比较成功率、工具调用错误、轮数、token、延迟、成本和安全违规。

### 原则 5：高风险动作必须分层防御

权限不能只靠 prompt。需要路径和命令的确定性检查、最小权限、输出校验、审计日志、失败阈值、可撤销设计，以及必要时 human-in-the-loop。

### 原则 6：上下文不是越多越好

Agent 需要选择、压缩和结构化上下文；工具结果属于不可信数据，不能升级为系统指令。MCP 解决的是标准化上下文与工具交换，不替 Agent 决定如何规划和使用上下文。

## 4. 当前产品定位与取舍

Equation 以可靠单 Agent 的编码任务能力为主线，采用“薄运行时、强任务能力”。模型负责规划、选择工具、理解失败和修正判断；运行时只承接必要的上下文、预算、权限和真实结果反馈。

- 先完成观察代码、修改、验证和修复的纵向闭环，再扩展长期记忆与外部工具。
- 推理策略、记忆作用域和执行权限独立配置；不能通过推理档位或历史记录扩权。
- 记忆先解决选择、压缩、来源与冲突，再决定存储和检索组件。
- 工具先解决有效粒度、明确反馈及执行边界，再增加数量或并行。
- 通用框架、向量库、多 Agent 和服务化只有在实际任务证明必要后才引入。

## 5. 评测与增量开发方法

当前已落地的是第 9 阶段模块化和第 10 阶段离线评测基础：65 项单元测试、14 个离线 case。它们不证明真实模型任务成功率；原先设想的 50 个在线编码任务、费用统计和生产服务未完成，不能计入现状。完整阶段及首个开发单元以 [路线图](../ROADMAP.md) 为准。

### 离线质量门

保持现有回归和基线，用可编排假模型覆盖计划、工具选择、失败修正、预算、取消和完成状态；在隔离临时工作区验证安全、压缩、冲突和恢复。不读取真实密钥、不访问外网、不修改仓库文件。

对故意收紧的工具契约先说明变化，新增拒绝用例，再检查兼容行为；不能通过改写基线掩盖实现缺陷。未覆盖的平台或缺失依赖要明确报告。

### 单独授权的真实模型实验

与默认测试分开，在独立隔离环境执行真实缺陷修复、多文件改动、失败修复、长上下文与恢复任务。使用 Agent 不可修改的验收器，并设置独立验收任务；固定模型与配置，重复运行后报告任务成功率、违规、无效调用、恢复结果和有依据的用量/延迟/费用。

先取得在线基线再确定效果目标，不虚构成功率、不以单次 Demo 代替评测，也不因离线安全用例全部通过宣称绝对安全。

### 增量原则

每次只完成一个可运行成果和对应测试。新增机制必须回答：解决了哪个已观察到的失败，怎样测量改善，是否存在更简单的实现。设计只更新对应现有文档，运行命令只在产品运行手册维护。

### 可选副线（保留历史编号）

以下第 14–16 阶段是早期职业发展方向，不作为首个完整 Agent 版本的验收条件；没有单独立项时不并行铺开。

### 第 14 阶段：模型算法基础副线（并行推进）

仅在独立安排时间与目标后推进，不阻塞 Agent 主线。

学习：

```text
线性代数、概率、交叉熵、梯度下降
PyTorch tensor/autograd/module/optimizer/dataloader
Transformer：tokenization、embedding、attention、MLP、residual、normalization
训练：train/validation、overfitting、learning rate、mixed precision
```

实践：

```text
用 PyTorch 实现一个小 Transformer 或 mini GPT。
在小数据上完成训练、验证、保存、加载和生成。
记录 loss 曲线、超参数、失败实验和显存/速度。
```

交付物：

```text
第二个独立作品：mini-transformer-lab
```

### 第 15 阶段：微调、偏好与 Agentic 数据

学习：

```text
LoRA、SFT、数据格式、DPO、reward/grader、RLHF/RLAIF、PPO/GRPO 基本思想
```

实践：

```text
使用小型开源模型做 LoRA/SFT。
构造工具选择或任务分解数据集。
用固定 eval 比较 base 与 fine-tuned 模型。
至少做一个 DPO 或基于 grader 的小实验；重点理解数据和评测，不追求大算力。
```

交付物：

```text
训练脚本、数据说明、实验表、模型卡、失败分析
```

### 第 16 阶段：求职包装与面试

至少形成两个作品：

```text
项目一：可评测、可观察、可恢复的 Coding/Knowledge Agent
项目二：PyTorch Transformer + 微调实验
```

材料：

```text
项目 README、架构图、安全设计、eval 报告、实验报告、演示视频
一页中文简历、一页项目深挖、30 道面试追问
算法与数据结构基础题、Python、Linux、网络/API、ML/DL/Transformer 问答
```

## 6. 开发投入比例建议

```text
40%：主项目编码和测试
25%：模型与数学基础
20%：评测、论文和官方文档
15%：算法题、复盘、英文技术表达和求职材料
```

每个学习周期都应留下四类证据：

```text
一个可运行增量
一组自动测试或评测结果
一页设计/实验说明
一条开发日志
```

## 7. 下一步入口

当前任务、顺序和完成标准统一查看 [ROADMAP](../ROADMAP.md)。旧的“冻结 v1、模块化 v2、建立首份 eval”里程碑已由第 9–10 阶段成果取代，不再作为下一步。

## 8. 暂时不要做的事

```text
不要一开始就上多 Agent。
不要同时学习五个 Agent 框架。
不要先做漂亮 Web UI，却没有 eval。
不要直接训练大模型；先用小模型完成完整实验闭环。
不要把“会调用 LangChain”当成算法能力。
不要只记录成功 Demo，要保留失败样本和改进前后数据。
```

## 9. 推荐的求职定位

现阶段最合理的主定位是：

```text
大模型应用算法工程师 / Agent 算法工程师 / LLM 应用工程师
```

简历主叙事应是：

```text
我不是只调用框架，而是从零实现了 Agent loop、工具协议、安全边界、错误恢复、日志和上下文压缩；
下一版用 eval 驱动模块化、RAG、MCP 和生产化，并用 PyTorch/微调项目补齐模型算法基础。
```

如果未来想投“模型训练 / 后训练算法工程师”，必须进一步用训练实验、论文复现、PyTorch/分布式能力和可量化结果证明，而不能只依靠当前 Agent 项目。

## 10. 当前开发入口

下一次说“继续”时，按下面顺序：

```text
1. 阅读 class/ROADMAP.md
2. 阅读 class/docs/module-boundaries.md 的已确认设计
3. 查看 class/notes/learning-log.md
4. 进入 equation/ 做当前里程碑
5. 完成后更新开发日志
```

## 11. 调研来源（访问日期：2026-07-17）

Agent 设计与协议：

- OpenAI, *A practical guide to building agents*: https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/
- Anthropic, *Building effective agents*: https://www.anthropic.com/research/building-effective-agents
- OpenAI, *Agent evals*: https://platform.openai.com/docs/guides/agent-evals
- Model Context Protocol, *Architecture overview*: https://modelcontextprotocol.io/docs/learn/architecture

岗位样本：

- OpenAI, *Research Engineer, Frontier Evals & Environments*: https://openai.com/careers/research-engineer-frontier-evals-and-environments-san-francisco/
- 快手 AI Agent 大模型算法工程师岗位样本: https://www.nowcoder.com/jobs/detail/452734?urlSource=sitemap
- 字节跳动大模型算法工程师（Commercial AI）岗位样本: https://www.nowcoder.com/jobs/detail/380465
- 上海人工智能实验室 Agent 知识库方向岗位样本: https://www.nowcoder.com/jobs/detail/409125
- 大模型算法工程师应用岗位样本（RAG、PyTorch、检索排序）: https://www.nowcoder.com/jobs/detail/445450

说明：岗位链接只是 2026-07-17 的样本，不代表所有公司，也不保证长期有效。开发路线提取的是多个岗位和官方资料的共同能力，不是围绕某一个招聘启事定制。
