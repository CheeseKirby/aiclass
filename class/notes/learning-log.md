# Equation 开发日志

> 第 0–8 阶段完整历史日志已归档到 `archive/learning-log-2026-07.md`。
>
> 本文件从第 9 阶段开始只记录当前状态、阶段结论和下一步，不再重复保存大段运行手册。

## 当前状态

```text
第一季第 0–8 阶段：已完成
当前版本：Equation v2 模块化原型
测试基线：65 项自动测试通过，14/14 离线 eval 通过
已完成阶段：第 10 阶段：Agent Eval 与数据闭环
当前阶段：第 11 阶段：RAG 与信息检索
下一里程碑：定义检索接口并建立 RAG eval
```

## 记录模板

```markdown
## 日期：主题

### 学到了什么

### 做了什么

### 验证结果

### 设计取舍或问题

### 下一步
```

## 2026-07-17：第一季结课和第二季路线确认

### 结论

```text
第 0–8 阶段已完成。
Equation v1 已支持工具调用、文件操作、受限命令、日志、错误恢复、有限重试和上下文压缩。
当前项目通过 37 项自动测试。
第二季主线为模块化、Agent Eval、RAG、MCP、生产化和模型算法基础。
```

### 下一步

```text
从第 9 阶段开始。
先冻结 v1 行为并整理 CLI 回归清单，再设计模块边界。
```

## 2026-07-17：文档结构整理

### 做了什么

```text
建立 class/docs/README.md 作为统一文档导航。
把早期课程大纲和课程计划移动到 class/docs/archive/。
把第一季完整路线移动到 class/docs/archive/first-season-roadmap.md。
把第一季完整学习日志移动到 class/notes/archive/learning-log-2026-07.md。
将 next-learning-plan.md 简化命名为 learning-plan.md。
精简根 README、课程 README、ROADMAP 和实践 README。
删除 equation/README.md 与 prototype/README.md 的重复职责。
```

### 整理后的规则

```text
ROADMAP.md 只记录当前阶段和阶段总览。
learning-plan.md 只保存详细学习计划。
learning-log.md 只追加当前学习记录。
archive/ 保存已完成阶段的长篇历史资料。
equation/README.md 是唯一运行手册。
prototype/README.md 只解释原型代码结构。
```

### 下一步

```text
开始第 9 阶段：建立 v1 CLI 回归清单和模块依赖图。
```

## 2026-08-31：项目更名为 Equation

### 做了什么

```text
将 Agent 的正式名称从 Mini Code Agent 统一为 Equation。
将实践项目目录从 myclaude/ 重命名为 equation/。
同步更新代码启动标题、示例文件、当前文档和全部目录路径引用。
保留 --mini-agent 等现有 CLI 参数，避免破坏 v1 外部行为。
```

### 验证目标

```text
全仓库不再存在失效的 myclaude/ 路径引用。
Equation 的语法检查和原有 37 项自动测试继续通过。
```

## 2026-08-31：建立 Equation v1 CLI 回归基线

### 做了什么

```text
新增一组集中式 CLI 回归测试，冻结名称、配置脱敏、六个工具、文件协议、写入备份、Agent 入口和错误分类等外部行为。
新增简短的 CLI 基线说明，不拆分 main.py，也不引入新的测试依赖。
```

### 验证结果

```text
46 项自动测试全部通过。
prototype/main.py 和 prototype/hello.py 语法检查通过。
测试使用临时项目目录并模拟在线入口，不访问网络、真实密钥或仓库文件。
```

### 下一步

```text
梳理 main.py 的函数依赖关系，设计最小模块边界，再从纯函数开始迁移。
```

## 2026-08-31：完成 v2 模块边界设计

### 学到了什么

```text
模块拆分的关键不是文件数量，而是保持单向依赖和唯一配置来源。
main.py 需要暂时保留为兼容入口，避免重构同时破坏原有 CLI。
```

### 做了什么

```text
根据 main.py 的 55 个顶层函数整理出 config、tools、agent_logging、context、agent、cli 六个模块。
确定依赖方向、兼容规则和五步迁移顺序，没有创建空模块或移动现有代码。
```

### 验证方式

```text
核对源码函数调用和测试中的 main.py 引用。
运行全部自动测试和语法检查，确认本阶段只有文档与路线状态变化。
```

### 下一步

```text
迁移第一批无文件副作用的纯函数，并保留 main.py 兼容导出。
```

## 2026-08-31：完成第 9 阶段模块化成果

### 学到了什么

```text
兼容入口和实现模块应分离；配置值只保留一个权威来源。
模块边界不仅要写在文档中，还应由自动测试约束依赖方向和函数所有权。
eval seed 先定义稳定任务与预期，不必过早建设复杂 runner。
```

### 做了什么

```text
将 main.py 的 55 个实现函数拆分到 config、tools、agent_logging、context、agent、cli。
main.py 缩减为显式兼容导出和 cli.main 入口，保留原有 CLI 行为。
迁移测试替换点到函数所属模块，避免复制可变配置。
建立 10 个覆盖读、搜、写、替换、命令、安全和恢复的 eval seed。
新增模块边界与 eval seed 校验测试，没有增加运行依赖。
```

### 验证结果

```text
54 项自动测试全部通过。
全部 prototype Python 文件通过语法检查。
v1 CLI 兼容、安全路径、敏感文件、命令白名单、日志脱敏和上下文压缩边界保持不变。
测试不访问网络、真实密钥或仓库文件。
```

### 下一步

```text
进入第 10 阶段，实现隔离工作区中的最小 eval runner，并生成首份 baseline 报告。
```

## 2026-09-03：Equation 转为正式 Agent 项目定位

### 做了什么

```text
将根目录和运行手册统一为 Equation 产品说明。
将 class/ 定位为开发路线、架构决策、开发日志与历史资料。
保留历史复盘中的旧指标，并明确其不代表当前状态。
GitHub 仓库名称保持 beru，Agent 与项目正式名称统一为 Equation。
```

### 当前结论

```text
Equation 已具备模块化核心运行时、确定性安全边界、54 项自动测试和首批 10 个 eval seed。
当前继续推进第 10 阶段：实现隔离 eval runner 和 baseline 报告。
```
## 2026-09-03：完成第 10 阶段 Agent Eval 基础

### 学到了什么

```text
工具契约评测和 Agent 行为评测必须分开，不能把预期工具提前交给 Agent。
评测可信度首先来自隔离、严格 schema 和可复现结果，而不是复杂 grader。
工具执行上下文应显式传入，避免测试通过修改全局项目根目录实现隔离。
```

### 做了什么

```text
新增离线 eval runner，支持严格 JSONL 校验、case 选择、JSON 报告和稳定退出码。
把 seed 扩展为 10 个工具 case 与 4 个 Agent case，并在独立临时工作区运行。
为文件工具加入显式 ToolContext，修复 replace_text 备份路径仍依赖全局根目录的问题。
文件遍历跳过符号链接和解析后越界项，避免搜索跨出显式工作区。
正式提供 --offline-agent，同时保留 --mini-agent 兼容入口。
新增 offline-v1 baseline、CI 质量门和第 10 阶段说明。
```

### 验证结果

```text
65 项自动测试全部通过。
14/14 离线 eval case 通过，其中工具 10/10、Agent 4/4、安全 3/3。
Black、py_compile 和 git diff --check 通过。
测试和 eval 不访问真实密钥、模型客户端或外部网络，也不修改仓库文件。
```

### 设计取舍

```text
grader 暂时与 runner 放在同一文件，避免过早拆分空模块。
baseline 只记录离线可测指标，不虚构 token、API 成本或模型延迟。
日常 eval 结果不提交，仓库只保留命名 baseline。
```

### 下一步

```text
进入第 11 阶段，先定义最小检索数据契约和 RAG eval，再实现具体 Retriever。
```
