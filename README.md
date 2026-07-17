# Mini Agent 学习项目

这是一个从零学习并实现 AI Coding Agent 的工作区，包含课程资料和可运行的 Python 实践项目。

## 当前状态

```text
第一季第 0–8 阶段：已完成
当前版本：Mini Code Agent v1
测试基线：37 项自动测试通过
当前阶段：第 9 阶段准备——模块化与工程基线
当前里程碑：冻结 v1 行为、建立回归清单、设计模块边界
```

## 目录

```text
class/      当前学习路线、课程文档、学习日志和历史归档
myclaude/   Mini Code Agent 实践代码、示例和测试
```

## 从哪里开始

### 继续学习

依次阅读：

```text
class/ROADMAP.md
class/docs/learning-plan.md
class/notes/learning-log.md
```

### 了解已完成项目

```text
class/docs/project-retrospective.md
myclaude/README.md
```

### 查看全部文档

```text
class/docs/README.md
```

## 快速验证

在 `myclaude/` 目录运行：

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python -m py_compile prototype\main.py
```

## 工作约定

- 课程、路线和学习日志放在 `class/`。
- 实践代码、测试和示例放在 `myclaude/`。
- 历史资料放在 `class/docs/archive/` 和 `class/notes/archive/`。
- 不提交 `.env`、API key、日志、缓存和备份文件。

## GitHub

```text
https://github.com/CheeseKirby/miniagent
```