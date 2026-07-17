# 学习路线

> 状态更新：2026-07-17
>
> 第 0–8 阶段已经全部完成。下文作为第一季学习档案保留，不再表示“当前待办”。
>
> 八阶段成果复盘：`docs/project-retrospective.md`
>
> 下一阶段路线：`docs/next-learning-plan.md`

## 第二季当前状态

```text
[已完成] 第一季第 0–8 阶段
[已完成] 八阶段项目总复盘
[已完成] 求职导向学习路线制定
[当前] 第 9 阶段准备：冻结 v1、建立回归清单、设计模块边界
[下一里程碑] 完成模块化 v2，并建立首批 Agent eval
```

第二季按照能力里程碑推进。进入下一阶段的依据是交付物、测试、评测和学习日志。

## 第一季完成情况

```text
[完成] 第 0 阶段：理解项目目标
[完成] 第 1 阶段：命令行聊天工具
[完成] 第 2 阶段：文件读取
[完成] 第 3 阶段：文件列表与文本搜索
[完成] 第 4 阶段：Tool Calling
[完成] 第 5 阶段：文件写入与局部修改
[完成] 第 6 阶段：受限命令执行
[完成] 第 7 阶段：最小 Agent Loop
[完成] 第 8 阶段：安全、日志、测试、恢复与上下文压缩
```

---

## 第一季原始路线（已完成）

这条路线的原则是：先跑通，再变聪明；先理解核心循环，再扩展功能。

## 目录约定

课程内容放在：

```text
class/
```

实践项目代码放在：

```text
myclaude/
```

所以本路线里提到的代码产物，例如 `prototype/main.py`，实际路径是：

```text
../myclaude/prototype/main.py
```

所有 `python prototype/...` 命令默认都在 `myclaude/` 目录运行。

学习日志仍然记录在：

```text
notes/learning-log.md
```

## 第 0 阶段：理解项目目标

先阅读：

```text
docs/planning-phase.md
```

你要理解：

```text
GPT 本身不会读文件、不会改代码、不会跑命令。
它只能告诉你的程序：我想调用哪个工具。
真正执行动作的是你的程序。
```

本阶段产物：

```text
能用自己的话解释：GPT 是大脑，工具是手和眼睛。
```

指挥 Codex 的提示词：

```text
请用非常简单的中文解释这个项目的核心原理：
GPT、工具调用、文件操作、命令执行、agent loop 分别是什么。
解释完后问我 3 个小问题，确认我理解了再进入下一阶段。
```

## 第 1 阶段：做一个命令行聊天工具

你要学习：

```text
如何调用 OpenAI API
如何从终端读取用户输入
如何把模型回答显示出来
```

本阶段产物：

```text
../myclaude/prototype/main.py
```

它暂时只会聊天，不会读文件。

指挥 Codex 的提示词：

```text
请带我实现第 1 阶段：一个最小 Python 命令行聊天工具。
要求：
1. 先解释涉及的概念。
2. 再创建最小代码。
3. 每个函数都用简单语言解释。
4. 不要一次加入文件读写、工具调用等高级功能。
5. 最后告诉我如何运行。
```

## 第 2 阶段：让程序能读文件

你要学习：

```text
read_file 工具是什么
为什么 GPT 不能自己读文件
工具结果为什么要返回给 GPT
```

本阶段产物：

```text
一个 read_file(path) 函数
```

指挥 Codex 的提示词：

```text
请在第 1 阶段基础上加入 read_file 工具。
先用生活化例子解释 tool calling。
然后实现一个最小 read_file(path)。
要求只允许读取当前项目目录里的文件。
```

## 第 3 阶段：让程序能找代码

你要学习：

```text
list_files
search_text
为什么 coding agent 需要先搜索上下文
```

本阶段产物：

```text
list_files()
search_text(keyword)
```

指挥 Codex 的提示词：

```text
请加入 list_files 和 search_text 两个工具。
要求：
1. 忽略 .git、node_modules、venv、__pycache__、dist、build。
2. 先解释为什么不能把整个项目一次性塞给 GPT。
3. 代码保持简单，适合初学者阅读。
```

## 第 4 阶段：让 GPT 能请求工具

你要学习：

```text
function calling / tool calling
工具 schema
模型返回 tool call
程序执行工具
把工具结果发回模型
```

本阶段产物：

```text
一个最小 agent loop
```

指挥 Codex 的提示词：

```text
请把 read_file、list_files、search_text 接入 OpenAI tool calling。
要求：
1. 先画出请求流程。
2. 再写最小代码。
3. 代码里只保留这 3 个工具。
4. 每一步都解释为什么需要。
```

## 第 5 阶段：让程序能修改文件

你要学习：

```text
write_file
备份
diff
为什么修改文件比读取文件危险
```

本阶段产物：

```text
write_file(path, content)
```

第一版可以用完整文件覆盖。以后再升级成 patch。

指挥 Codex 的提示词：

```text
请加入 write_file 工具，但要保持安全。
要求：
1. 只能写当前项目目录。
2. 写入前创建 .bak 备份。
3. 写完后显示 git diff 或文件差异。
4. 先解释风险，再写代码。
```

## 第 6 阶段：让程序能运行命令

你要学习：

```text
run_command
stdout / stderr
exit code
timeout
命令白名单
```

本阶段产物：

```text
run_command(command)
```

第一版只允许少数安全命令。

指挥 Codex 的提示词：

```text
请加入 run_command 工具。
要求：
1. 只允许 python、pytest、git diff 这几类命令。
2. 加 timeout。
3. 返回 stdout、stderr、exit code。
4. 解释为什么不能让 AI 随便执行任何命令。
```

## 第 7 阶段：形成最小 AI coding agent

你要学习：

```text
任务 -> 思考 -> 调工具 -> 看结果 -> 继续 -> 总结
```

本阶段产物：

```text
一个可以读文件、找代码、改文件、跑命令的 mini code agent
```

指挥 Codex 的提示词：

```text
请把前面的工具串成一个最小 agent loop。
目标：
用户输入“解释这个项目”或“修复这个 Python 文件”，agent 可以自己读文件、必要时修改文件、运行命令检查结果。
请保持代码短小，并在完成后带我逐行理解核心循环。
```

## 第 8 阶段：复盘和升级

你要学习：

```text
安全权限
patch 替代完整覆盖
日志
测试
错误恢复
上下文压缩
```

指挥 Codex 的提示词：

```text
请 review 当前 mini code agent。
重点找：
1. 哪些地方不安全。
2. 哪些地方太笨。
3. 哪些地方适合下一步升级。
请不要直接大改代码，先用简单中文解释。
```
