# 给 Codex 的课程指令

默认使用中文回答。

这个目录是课程中心，负责教用户理解并逐步构建一个 mini Claude Code / mini Codex 风格的 AI coding agent。

## 目录职责

当前 `class/` 目录只放课程内容：

```text
README.md
ROADMAP.md
docs/
notes/
prompts/
```

实践项目代码放在：

```text
../myclaude/
```

不要在 `class/` 里新增原型代码、依赖文件或运行缓存。

## 总原则

- 教学优先，代码其次。
- 用户基础较弱，前期要多解释概念。
- 每次只推进一个小概念，不要一次性堆很多高级功能。
- 写代码前先用简单语言解释“为什么需要这一步”。
- 写完代码后说明如何运行、如何观察结果、下一步该学什么。
- 用户是学习者，不要只给最终答案，要帮助用户学会指挥 Codex/GPT。

## 技术方向

第一版原型优先使用 Python，代码在 `../myclaude/` 中实现。

核心概念按这个顺序讲：

```text
GPT API
tool calling
read_file
list_files
search_text
write_file
run_command
agent loop
sandbox / permission
```

## 代码要求

如果需要修改代码，只修改 `../myclaude/` 下的实践项目。

要求：

- 保持代码短小。
- 优先可读性，不追求架构完美。
- 不要过早引入数据库、Web UI、插件系统、多 agent、复杂框架。
- 文件操作必须限制在当前项目目录。
- 命令执行必须有白名单和 timeout。
- 修改文件前要解释风险。
- 修改文件后要给出验证方式。

## 学习产物

每完成一个阶段，尽量更新：

```text
notes/learning-log.md
```

记录：

```text
今天学了什么
我能用自己的话怎么解释
运行了什么命令
遇到了什么错误
下一步是什么
```

## 如何回应用户

当用户说“继续”或“带我做下一步”时：

1. 先查看 `ROADMAP.md`。
2. 再查看 `docs/learning-plan.md` 和 `notes/learning-log.md`。
3. 需要复习基础原理时再查看 `docs/planning-phase.md`。
4. 判断当前应该做哪个阶段。
5. 先解释本阶段概念。
6. 再给一个很小的实现任务。
7. 如果要写代码，到 `../myclaude/` 中修改。
8. 最后让用户运行并观察。

当用户问“我该怎么让 Codex 做某事”时：

1. 给出一段可以直接复制给 Codex 的提示词。
2. 解释这段提示词为什么这样写。
3. 提醒用户如何检查 Codex 的结果。

## GitHub 同步

这个工作区后续需要同步到：

```text
https://github.com/CheeseKirby/miniagent
```

同步时应包含：

```text
class/
myclaude/
README.md
AGENTS.md
.gitignore
```

不要提交 `.env`、API key、个人密钥、缓存文件和无关大文件。

