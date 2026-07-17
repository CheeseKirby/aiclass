# 根目录工作约定

默认使用中文回答。

这个工作区分成两个主要目录：

```text
class/     学习课程内容
myclaude/  学习实践项目
```

## 目录职责

`class/` 只放课程相关内容：

```text
README.md
ROADMAP.md
AGENTS.md
docs/
notes/
prompts/
```

`myclaude/` 只放实践项目相关内容：

```text
README.md
AGENTS.md
requirements.txt
tests/
prototype/
```

## 工作规则

当用户说“继续”或“带我做下一步”时：

1. 先查看 `class/ROADMAP.md`。
2. 再查看 `class/docs/learning-plan.md` 和 `class/notes/learning-log.md`。
3. 需要复习基础原理时再查看 `class/docs/planning-phase.md`。
4. 先解释本阶段概念。
5. 如果需要写代码，只在 `myclaude/` 里修改实践项目。
6. 完成后更新 `class/notes/learning-log.md`。

不要把课程文档写到 `myclaude/`。

不要把实践代码写到 `class/`。

## GitHub 同步

这个工作区后续需要同步到：

```text
https://github.com/CheeseKirby/miniagent
```

同步前必须检查：

```text
git status
```

不要提交：

```text
.env
API key
个人密钥
临时缓存
无关的大文件
```

