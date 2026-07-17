# 下一阶段学习计划：从 Mini Agent 到大模型算法求职项目

> 制定日期：2026-07-17
>
> 目标：把当前“教学型 Mini Code Agent”升级成能够用于大模型应用算法 / Agent 算法岗位求职的作品，同时补齐模型算法基础。

## 0. 当前学习状态

```text
第一季（第 0–8 阶段）：已完成
当前版本：Mini Code Agent v1 教学原型
当前测试基线：37 项自动测试通过
当前主线：准备进入第 9 阶段“模块化与工程基线”
当前里程碑：冻结 v1 行为、建立回归清单、设计模块边界
```

本路线按照能力完成度推进，不设置固定周数或截止日期。判断是否进入下一阶段，只看当前阶段的概念、实践、测试、评测和文档是否达到完成标准。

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

## 4. 你的当前能力与目标差距

| 能力 | 当前水平 | 下一目标 |
|---|---|---|
| Agent loop | 已从零实现 | 用任务评测证明可靠性 |
| Tool calling | 已实现私有工具协议 | 增加 MCP，并比较两种接入方式 |
| 安全 | 有路径、敏感文件、白名单、timeout | 加权限级别、审批、幂等、prompt injection 测试 |
| 日志与恢复 | 有 JSONL、分类、有限重试 | 加 trace id、指标聚合、失败案例库和可视化报告 |
| 上下文 | 有规则压缩 | 精确 token 预算、语义摘要、checkpoint、长期记忆 |
| RAG | 基本没有 | hybrid retrieval + rerank + 引用 + 检索/生成评测 |
| 工程 | 单文件 CLI | 模块化、类型、异步 API、Docker、配置和 CI |
| 模型算法 | 尚未形成项目证据 | PyTorch Transformer、LoRA/SFT、DPO/RL 基础实验 |
| 求职材料 | 有完整学习日志 | 两个作品、量化报告、架构文档、简历和面试题 |

## 5. 主线学习路线（按能力里程碑推进）

每个阶段都按照完成标准推进，不设置固定时长。可以调整投入节奏，但应保持学习顺序，避免同时铺开过多主题。

### 第 9 阶段：模块化与工程基线

学习：

```text
模块边界、依赖方向、类型提示、配置管理、测试分层、可复现环境
```

实践：

```text
把 main.py 拆成 config、tools、agent、context、logging、cli。
先写结构和回归测试，再搬代码，不改变外部 CLI 行为。
增加 pyproject.toml、固定依赖版本、格式化和类型检查。
```

交付物：

```text
模块化 v2、架构图、迁移说明、全部回归测试通过
```

### 第 10 阶段：Agent Eval 与数据闭环

学习：

```text
任务集、轨迹、最终结果 grader、过程 grader、LLM-as-judge、方差、回归基线
```

实践：

```text
建立 50 个 coding-agent 小任务。
记录预期文件变化、允许工具、最大轮数和成功条件。
输出 success rate、平均轮数、工具错误率、延迟、token/成本、安全拒绝率。
把真实失败自动沉淀为 regression case。
```

交付物：

```text
evals/ 数据集、评测 runner、JSON/Markdown 报告、baseline 对比
```

这是整个下一阶段最重要的一步。没有 eval，就无法判断 RAG、记忆、框架或模型升级到底有没有帮助。

### 第 11 阶段：RAG 与信息检索

学习顺序：

```text
关键词/BM25 -> embedding -> hybrid retrieval -> rerank -> 引用 -> RAG eval
```

实践：

```text
为课程和代码仓库做 knowledge agent。
比较 chunk size、top-k、纯向量、BM25、hybrid、rerank。
分别测 retrieval recall 和最终回答正确率，不能只看“回答像不像”。
```

交付物：

```text
可引用来源的知识 Agent、检索实验表、错误分析报告
```

### 第 12 阶段：MCP、状态与持久执行

学习：

```text
MCP host/client/server、tools/resources/prompts、能力协商、session、checkpoint、幂等和恢复
```

实践：

```text
把 read/search 工具做成一个本地 MCP server。
让 Agent 同时支持原生函数工具和 MCP 工具。
增加任务 checkpoint、取消、恢复和高风险动作人工确认。
```

交付物：

```text
MCP server、协议对比文档、可中断并恢复的长任务演示
```

### 第 13 阶段：生产化 Agent 服务

学习：

```text
FastAPI、async、任务队列、Docker、认证、限流、观测、配置、部署和故障处理
```

实践：

```text
把 CLI 保留为调试入口，同时提供 API。
增加 request/run id、结构化指标、超时、取消、并发限制和审计。
建立 prompt injection、越权工具、恶意文件内容和重复副作用测试。
```

交付物：

```text
Docker 可运行服务、API 文档、监控指标、安全测试报告
```

### 第 14 阶段：模型算法基础副线（并行推进）

持续投入这条副线，不要等 Agent 工程全部结束后才开始。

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

## 6. 学习投入比例建议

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
一条学习日志
```

## 7. 接下来的两个里程碑

### 里程碑 A：冻结 v1，设计模块边界

```text
1. 给当前 CLI 建完整回归清单。
2. 画 main.py 的依赖图。
3. 设计 config/tools/agent/context/logging/cli 六个模块。
4. 先移动纯函数：路径检查、参数解析、错误分类、上下文统计。
5. 每次移动后运行 37 项测试。
```

### 里程碑 B：完成模块化 v2，并建立第一个 eval

```text
1. 完成剩余模块迁移，保持 CLI 参数兼容。
2. 加类型提示和静态检查。
3. 建立 10 个最小 Agent 任务作为 eval seed。
4. 输出第一个 baseline：成功率、平均轮数、工具错误、安全拒绝。
5. 写一页“为什么没有马上做多 Agent”。
```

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

## 10. 当前学习入口

下一次说“继续”时，按下面顺序：

```text
1. 阅读 docs/project-retrospective.md
2. 阅读本文件第 9 阶段
3. 查看 notes/learning-log.md 最后一条
4. 进入 ../myclaude/ 做模块化前的回归基线
5. 完成后更新学习日志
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

说明：岗位链接只是 2026-07-17 的样本，不代表所有公司，也不保证长期有效。学习路线提取的是多个岗位和官方资料的共同能力，不是围绕某一个招聘启事定制。