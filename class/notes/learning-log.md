# 当前学习日志

> 第一季完整学习日志已归档到 `archive/learning-log-2026-07.md`。
>
> 本文件从第二季开始只记录当前状态、阶段结论和下一步，不再重复保存大段运行手册。

## 当前状态

```text
第一季第 0–8 阶段：已完成
当前版本：Mini Code Agent v1
测试基线：37 项自动测试通过
当前阶段：第 9 阶段准备
当前里程碑：冻结 v1、建立回归清单、设计模块边界
下一里程碑：完成模块化 v2，并建立首批 Agent eval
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
Mini Code Agent v1 已支持工具调用、文件操作、受限命令、日志、错误恢复、有限重试和上下文压缩。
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
删除 myclaude/README.md 与 prototype/README.md 的重复职责。
```

### 整理后的规则

```text
ROADMAP.md 只记录当前阶段和阶段总览。
learning-plan.md 只保存详细学习计划。
learning-log.md 只追加当前学习记录。
archive/ 保存已完成阶段的长篇历史资料。
myclaude/README.md 是唯一运行手册。
prototype/README.md 只解释原型代码结构。
```

### 下一步

```text
开始第 9 阶段：建立 v1 CLI 回归清单和模块依赖图。
```