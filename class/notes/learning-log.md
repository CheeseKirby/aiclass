# 学习日志

## 2026-07-02

项目目标：

```text
以学习为主，在实践中理解如何用 Codex + GPT 开发一个 AI coding 工具原型。
```

今天建立了项目骨架：

```text
README.md
ROADMAP.md
AGENTS.md
prompts/codex-prompts.md
notes/learning-log.md
prototype/
```

我现在要先理解：

```text
GPT 是大脑，工具是手和眼睛。
GPT 不直接读文件、不直接改文件、不直接运行命令。
这些动作由我们的程序通过工具完成。
```

下一步：

```text
按 ROADMAP.md 的第 0 阶段开始。
```

## 2026-07-02：补充课程计划

今天新增了：

```text
docs/course-plan.md
AGENTS.md 中的 GitHub 同步约定
.gitignore
```

今天学了什么：

```text
学习 AI Agent 不能一开始就堆复杂功能。
更适合的路线是先补基础概念，再做最小代码，再把项目整理成能证明能力的材料。
```

我能用自己的话怎么解释：

```text
这个课程项目要同时解决三个问题：
1. 我是否理解 GPT API、工具调用和 agent loop。
2. 我是否能用 Python 做出一个小型 AI coding agent。
3. 我是否能用文档、GitHub、演示和面试回答证明自己的能力。
```

运行了什么命令：

```text
Get-Content README.md
Get-Content ROADMAP.md
Get-Content notes/learning-log.md
```

遇到了什么错误：

```text
当前目录还不是 Git 仓库，所以暂时不能直接确认 GitHub remote。
rg 在当前环境中运行被拒绝，改用 PowerShell 查看文件。
GitHub 仓库地址已写入课程计划和 AGENTS.md，方便以后持续同步。
新增 .gitignore，避免以后误把 .env、缓存、备份文件同步到 GitHub。
```

下一步：

```text
按 docs/course-plan.md 的第 0 阶段开始，先用自己的话解释 AI coding agent 的核心原理。
```

## 2026-07-02：整理 class 工作目录

今天调整了项目结构：

```text
class/
```

现在课程项目的主要内容都放在 `class/` 下：

```text
class/README.md
class/ROADMAP.md
class/AGENTS.md
class/docs/
class/notes/
class/prompts/
myclaude/prototype/
```

根目录只保留入口说明：

```text
README.md
AGENTS.md
.gitignore
```

我能用自己的话怎么解释：

```text
以后学习 AI Agent 这套课程时，先进入 class/。
这样文档、日志、提示词和代码不会散落在根目录，后续同步 GitHub 也更清楚。
```

下一步：

```text
后续课程文档在 class/ 里继续推进，原型代码在 myclaude/ 里继续推进。
```

## 2026-07-02：在 myclaude 创建实践项目并开始第 1 阶段

今天创建了实践项目工作目录：

```text
D:\git4admin\new claude\myclaude
```

以后课程文档、提示词和学习日志放在 `class/`。

实践项目代码放在 `myclaude/`。

第 1 阶段新增了：

```text
requirements.txt
prototype/main.py
prototype/README.md
```

今天学了什么：

```text
第 1 阶段先不做 AI coding agent 的全部功能，只做最基础的 GPT API 调用。
这个版本的程序负责：
1. 从终端读取我的输入。
2. 调用 OpenAI Responses API。
3. 把 GPT 的回答显示出来。
```

我能用自己的话怎么解释：

```text
现在 GPT 还不能读文件、改文件、跑命令。
它只是一个命令行聊天工具。
等我理解 API 调用后，再给它加 read_file 等工具。
```

遇到了什么环境问题：

```text
当前 PowerShell 找不到 python 和 py 命令。
Codex 环境里有一个自带 Python：
C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe

但是这个 Python 目前没有安装 openai 包。
```

下一步：

```text
安装 Python 和 openai 包，设置 OPENAI_API_KEY，然后运行 prototype/main.py。
```

## 2026-07-02：整理规划阶段

今天新增了：

```text
docs/planning-phase.md
```

它把规划阶段整理成一份更简单的入口文档，重点回答：

```text
1. 这个项目到底要做什么。
2. 第一版先不做什么。
3. Mini Code Agent 的最小能力范围。
4. 必须先理解的 6 个概念。
5. 怎么指挥 Codex/GPT 按阶段学习。
6. 规划阶段完成标准。
```

我能用自己的话怎么解释：

```text
规划阶段不是写很多代码，而是先确定学习边界。
第一版只做一个 mini code agent，先理解 GPT API、tool calling、文件工具、命令工具、agent loop 和安全限制。
```

下一步：

```text
先确认我能回答 docs/planning-phase.md 里的 6 个检查问题，再继续第 1 阶段。
```

## 2026-07-02：整理 class 和 myclaude 职责

今天把 `D:\git4admin\new claude` 下的内容重新整理成两个核心目录：

```text
class/     学习课程内容
myclaude/  学习实践项目
```

已经处理：

```text
1. class/ 保留 README.md、ROADMAP.md、AGENTS.md、docs/、notes/、prompts/。
2. myclaude/ 保留 README.md、AGENTS.md、requirements.txt、prototype/。
3. 把 myclaude/docs、myclaude/notes、myclaude/prompts 中的课程资料合并回 class/。
4. 删除重复的 class/prototype 和 myclaude/ROADMAP.md。
5. 清理 prototype/__pycache__ 和 _previous-root-entry 这类临时内容。
```

我能用自己的话怎么解释：

```text
以后先在 class/ 学概念、看路线、写学习日志。
真正写代码和运行命令时，再进入 myclaude/。
这样课程资料和实践项目不会混在一起。
```

下一步：

```text
按 class/docs/planning-phase.md 和 class/ROADMAP.md 继续学习。
如果需要写代码，只改 myclaude/ 下的实践项目。
```

## 2026-07-02：初始化 Git 同步入口

今天处理了 Git 状态：

```text
git init -b main
git remote add origin https://github.com/CheeseKirby/aiclass.git
```

当前状态：

```text
本地 Git 仓库已初始化。
origin 已指向 CheeseKirby/aiclass。
还没有 commit，也没有 push。
```

下一步如果要同步到 GitHub：

```text
git status
git add .gitignore AGENTS.md README.md class myclaude
git commit -m "chore: organize course and practice workspace"
git push -u origin main
```

## 2026-07-02：整理课程大纲

今天新增了：

```text
class/docs/course-outline.md
```

这份文档用来做课程总入口，重点整理：

```text
1. 学习者画像。
2. 总目标。
3. 课程主线。
4. 专业名词预备课。
5. 12 个学习阶段。
6. 每阶段的目标、概念、流程、实践任务和验收问题。
```

我能用自己的话怎么解释：

```text
course-outline.md 是总大纲。
course-plan.md 是更完整的求职课程计划。
planning-phase.md 是开始写代码前的规划说明。
ROADMAP.md 是每次继续时用来判断当前阶段的路线图。
```

下一步：

```text
从 class/docs/course-outline.md 的第 0 阶段开始，用自己的话解释 AI coding agent 的核心概念。
```

## 2026-07-02：补全新对话学习入口

今天继续完善：

```text
class/docs/course-outline.md
```

新增内容：

```text
1. 新对话窗口启动提示词。
2. 课程状态记录表。
3. 每节课固定模板。
4. 阶段完成标准。
5. 文件地图。
6. 学习过程红线。
7. 课程完成后的能力证明。
```

我能用自己的话怎么解释：

```text
以后换到别的对话窗口，也可以先让 Codex 读 course-outline.md。
它会知道课程资料在 class/，实践代码在 myclaude/，并且知道应该按哪个阶段继续。
```

下一步：

```text
在新对话窗口复制 course-outline.md 的启动提示词，开始第 0 阶段学习。
```
