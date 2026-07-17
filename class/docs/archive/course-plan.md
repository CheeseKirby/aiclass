# AI Agent 求职课程计划

> 状态说明（2026-07-17）：本文是早期完整课程设计档案，其中阶段编号与后来实际执行的 0–8 阶段路线不同。
> 当前进度请查看 `../../ROADMAP.md`、`../learning-plan.md` 和 `../../notes/learning-log.md`；本文仅作历史归档。

这份文档用于长期规划本项目的学习路线。目标不是快速堆功能，而是帮助学习者从基础较弱的状态，逐步做出可以展示、可以讲清楚、可以写进简历的 AI Agent 项目。

参考资料：

- 小林 AI 面试笔记：https://xiaolinnote.com/ai/
- MewCode Agent 项目：https://xiaolincoding.com/project/mewcode.html
- 智能 OnCall Agent 项目：https://xiaolincoding.com/project/aioncallagent.html
- OpenAI Function Calling：https://developers.openai.com/api/docs/guides/function-calling
- OpenAI Tools：https://developers.openai.com/api/docs/guides/tools

## 0. 目录约定

本工作区分成两个目录：

```text
class/     放课程内容、路线图、学习日志、提示词、求职材料
myclaude/  放学习实践项目，也就是 mini Claude / mini Codex 原型代码
```

因此，本文中提到的课程文件，例如：

```text
docs/course-plan.md
notes/learning-log.md
prompts/codex-prompts.md
```

都位于 `class/` 下。

本文中提到的实践代码，例如：

```text
prototype/main.py
prototype/hello.py
requirements.txt
```

都位于 `myclaude/` 下。

如果你正在 `class/` 目录阅读文档，实践代码的相对路径通常是：

```text
../myclaude/prototype/main.py
```

所有运行实践代码的命令，例如：

```powershell
python prototype/main.py
```

默认都在 `myclaude/` 目录执行。

## 1. 课程总目标

最终要证明的不是“我看过 AI Agent”，而是：

```text
我能用 Python 从零实现一个 mini Claude Code / mini Codex 风格的 AI coding agent。
我理解 GPT API、tool calling、文件工具、命令工具、agent loop、RAG、安全权限。
我能把项目讲给面试官听，并能现场演示。
```

课程结束时，尽量产出这些材料：

```text
1. 一个 mini code agent 项目
2. 一个 mini knowledge / oncall agent 项目
3. README 和项目设计文档
4. 学习日志 notes/learning-log.md
5. 一份面试问答清单
6. 一份简历项目描述
7. 一个可同步到 GitHub 的仓库
```

## 2. 学习原则

因为学习者基础较弱，课程前期必须慢一点。

每一阶段都按这个节奏走：

```text
先解释概念
再看一个生活化类比
再写最小代码
再运行观察
再记录学习日志
最后整理成面试表达
```

暂时不要急着做这些：

```text
复杂 Web UI
多 agent 系统
插件市场
企业级微服务
Kubernetes
复杂数据库
模型微调
```

原因很简单：前期最重要的是理解“AI coding agent 为什么能工作”，而不是把项目堆成看不懂的大系统。

## 3. 能力地图

这门课要训练 5 类能力。

### 3.1 基础开发能力

你需要能解释：

```text
Python 函数是什么
命令行是什么
文件路径是什么
JSON 是什么
环境变量是什么
API 请求是什么
```

这是前期补课重点。

### 3.2 大模型应用能力

你需要能解释：

```text
prompt 是什么
system message 是什么
模型为什么需要上下文
temperature 大概影响什么
streaming 输出是什么
```

### 3.3 Tool Calling 能力

你需要能解释：

```text
GPT 不会自己读文件
GPT 只能请求调用工具
真正执行工具的是我们的程序
工具执行结果要再发回 GPT
```

这是 mini Codex 的核心。

### 3.4 Agent 工程能力

你需要能解释：

```text
agent loop 是什么
为什么 agent 要反复观察工具结果
为什么 run_command 要有白名单和 timeout
为什么 write_file 比 read_file 更危险
为什么需要 sandbox / permission
```

### 3.5 求职证明能力

你需要能拿出：

```text
GitHub 仓库
项目截图或演示
技术文档
学习日志
面试问答
简历描述
```

只说“我会 LangChain”不够。更有说服力的是“我从零实现过一个最小 Agent，并能解释每个关键设计”。

## 4. 课程阶段总览

建议周期：10 到 12 周。

如果每天只有 1 小时，可以拉长到 16 周。不要赶进度，能讲明白比做得快更重要。

```text
第 0 阶段：学习准备和概念地图
第 1 阶段：Python 与命令行补课
第 2 阶段：GPT API 最小聊天程序
第 3 阶段：理解 tool calling
第 4 阶段：文件读取工具 read_file
第 5 阶段：文件列表和搜索工具 list_files / search_text
第 6 阶段：写文件工具 write_file
第 7 阶段：命令执行工具 run_command
第 8 阶段：最小 agent loop
第 9 阶段：安全权限和日志
第 10 阶段：RAG 入门和知识库 Agent
第 11 阶段：项目包装、简历和面试
```

## 5. 详细课程计划

### 第 0 阶段：学习准备和概念地图

本阶段先不写复杂代码。

要理解的概念：

```text
什么是 AI coding agent
GPT 是大脑，工具是手和眼睛
模型不会直接操作电脑
程序负责执行工具
```

生活化解释：

```text
GPT 像一个很聪明的指挥员。
read_file、write_file、run_command 像工具箱。
指挥员不能亲手打开你的文件，它只能说“我需要读这个文件”。
真正打开文件的是我们的 Python 程序。
```

小任务：

```text
阅读 README.md 和 ROADMAP.md。
用自己的话写 5 句话解释这个项目。
```

产物：

```text
notes/learning-log.md 更新一段“我理解的 AI coding agent”
```

检查问题：

```text
GPT 为什么不能自己读文件？
工具调用里，模型负责什么，程序负责什么？
```

### 第 1 阶段：Python 与命令行补课

本阶段只补项目马上会用到的基础，不系统学完整 Python。

要理解的概念：

```text
变量
字符串
列表
字典
函数
if 判断
for 循环
文件路径
命令行输入输出
```

小任务：

```text
写一个 prototype/hello.py。
它读取用户输入的名字，然后打印一段问候。
```

为什么需要这一步：

```text
后面的 agent 本质上也是命令行程序。
用户输入任务，程序处理任务，再把结果打印出来。
```

验证方式：

```powershell
python prototype/hello.py
```

产物：

```text
能解释 input()、print()、def function_name() 是什么
```

### 第 2 阶段：GPT API 最小聊天程序

要理解的概念：

```text
API
请求
响应
环境变量
API key
messages
system / user / assistant
```

小任务：

```text
实现 prototype/main.py。
它只做一件事：用户输入一句话，GPT 返回一句话。
```

为什么需要这一步：

```text
所有 Agent 都先从一次普通对话开始。
如果连普通对话都跑不通，后面的工具调用也无法调试。
```

验证方式：

```powershell
python prototype/main.py
```

观察重点：

```text
程序有没有读取 OPENAI_API_KEY
模型有没有返回回答
报错时能不能看懂错误信息
```

面试表达：

```text
我先实现了一个最小 CLI Chatbot，用它理解 OpenAI API 的 messages 结构和一次请求响应流程。
```

### 第 3 阶段：理解 tool calling

本阶段重点是概念，不急着做很多工具。

要理解的概念：

```text
tool schema
tool call
arguments
tool result
```

关键流程：

```text
用户提问
-> 程序把工具说明发给 GPT
-> GPT 返回“我想调用某个工具”
-> 程序执行工具
-> 程序把工具结果发回 GPT
-> GPT 基于结果继续回答
```

生活化解释：

```text
你问老师：“这个文件里写了什么？”
老师看不到你的电脑，所以老师说：“请帮我打开这个文件。”
你打开文件，把内容告诉老师。
老师再根据内容回答你。
```

小任务：

```text
先不用真实 OpenAI tool calling。
手写一个假工具调用流程，让程序根据用户输入决定是否调用 get_time()。
```

为什么需要这一步：

```text
先理解流程，再接真实 API，会少很多混乱。
```

### 第 4 阶段：文件读取工具 read_file

要理解的概念：

```text
文件路径
当前项目目录
相对路径
绝对路径
路径越界风险
文本文件
```

小任务：

```text
实现 read_file(path)。
只允许读取当前项目目录里的文本文件。
```

安全要求：

```text
不能读取项目目录外的文件
不能读取 .env
不能读取太大的文件
出错时返回清楚的错误信息
```

验证方式：

```powershell
python prototype/main.py
```

可以测试：

```text
请读取 README.md
请读取 ROADMAP.md
```

面试表达：

```text
我实现了 read_file 工具，并用路径检查限制访问范围，避免 Agent 读取项目外的敏感文件。
```

### 第 5 阶段：文件列表和搜索工具

要理解的概念：

```text
list_files
search_text
上下文
为什么不能把整个项目一次性发给 GPT
```

小任务：

```text
实现 list_files()
实现 search_text(keyword)
```

需要忽略：

```text
.git
node_modules
venv
__pycache__
dist
build
```

为什么需要这一步：

```text
真实 coding agent 不会一开始就知道所有文件。
它通常先列文件、搜索关键词，再决定读哪个文件。
```

验证方式：

```text
让 agent 找 ROADMAP.md
让 agent 搜索 tool calling
```

面试表达：

```text
我实现了 list_files 和 search_text，让 Agent 可以先定位上下文，再读取相关文件，避免把整个项目塞进上下文窗口。
```

### 第 6 阶段：写文件工具 write_file

要理解的概念：

```text
写文件
覆盖
备份
diff
修改风险
```

小任务：

```text
实现 write_file(path, content)
```

安全要求：

```text
只能写当前项目目录
写入前创建 .bak 备份
写完后提示用户查看差异
不要允许写 .env
不要允许写系统目录
```

为什么需要这一步：

```text
读文件只是“观察”，写文件是“改变世界”。
所以写文件必须更谨慎。
```

验证方式：

```text
让 agent 新建一个 notes/test.md
检查文件是否真的出现
检查备份和 diff 提示是否存在
```

面试表达：

```text
我把写文件设计成受限工具，写入前做路径检查，写入后保留可追踪的变更，避免 Agent 静默破坏项目文件。
```

### 第 7 阶段：命令执行工具 run_command

要理解的概念：

```text
stdout
stderr
exit code
timeout
白名单
```

小任务：

```text
实现 run_command(command)
```

第一版只允许：

```text
python
pytest
git diff
```

安全要求：

```text
必须有 timeout
必须有命令白名单
不能执行删除类命令
不能执行网络下载类命令
返回 stdout、stderr、exit code
```

为什么需要这一步：

```text
AI 如果能随便运行命令，会很危险。
所以命令执行必须像“带护栏的实验室”。
```

验证方式：

```powershell
python prototype/main.py
```

可以测试：

```text
请运行 python --version
请运行 git diff
```

面试表达：

```text
我实现了受限 run_command 工具，通过白名单和 timeout 控制风险，并把 stdout、stderr、exit code 返回给模型用于下一步判断。
```

### 第 8 阶段：最小 agent loop

要理解的概念：

```text
任务
思考
调用工具
观察结果
继续下一步
结束条件
```

小任务：

```text
把 read_file、list_files、search_text、write_file、run_command 串起来。
让 agent 可以完成一个很小的代码任务。
```

例子：

```text
解释这个项目的结构
给 README.md 增加一行说明
运行 python prototype/hello.py
```

核心流程：

```text
用户输入任务
-> GPT 判断是否需要工具
-> 程序执行工具
-> GPT 观察结果
-> GPT 决定继续或结束
```

面试表达：

```text
我实现了最小 agent loop，使模型可以在多轮工具调用中读取上下文、修改文件、运行检查，并在满足结束条件后总结结果。
```

### 第 9 阶段：安全权限和日志

要理解的概念：

```text
sandbox
permission
human-in-the-loop
操作日志
审计
```

小任务：

```text
给 write_file 和 run_command 增加人工确认。
记录每次工具调用日志。
```

为什么需要这一步：

```text
Agent 越能干，越需要边界。
权限系统不是高级功能，而是 Agent 能安全使用的基础。
```

验证方式：

```text
让 agent 尝试写文件，观察是否会询问确认。
让 agent 运行命令，观察日志是否记录。
```

产物：

```text
docs/safety-notes.md
```

### 第 10 阶段：RAG 入门和知识库 Agent

本阶段开始从 coding agent 扩展到业务 Agent。

要理解的概念：

```text
RAG
chunk
embedding
向量数据库
召回
重排
引用来源
幻觉
```

小任务：

```text
做一个 mini knowledge agent。
它可以读取 docs/ 下的课程文档，并回答“课程下一步该学什么”。
```

第一版可以先不用向量数据库：

```text
先用 search_text 做关键词检索。
理解检索增强生成的思想后，再升级 embedding。
```

为什么需要这一步：

```text
业务 Agent 通常不是凭空回答，而是先检索公司文档、知识库、日志或工单，再生成回答。
```

面试表达：

```text
我实现了一个小型知识库 Agent，先用关键词检索理解 RAG 流程，再计划升级到 embedding、rerank 和评测集。
```

### 第 11 阶段：项目包装、简历和面试

要整理的材料：

```text
README.md
docs/course-plan.md
docs/architecture.md
docs/safety-notes.md
notes/learning-log.md
docs/interview-qa.md
docs/resume-project.md
```

简历表达模板：

```text
从零实现 Python CLI Mini Code Agent，设计并实现 tool calling 流程和 agent loop，
支持文件读取、项目文件搜索、受限文件写入、白名单命令执行和人工确认。
通过路径限制、命令白名单、timeout 和工具调用日志降低 Agent 操作风险，
并沉淀项目文档、学习日志和面试问答。
```

面试时要能回答：

```text
Agent 和普通 Chatbot 的区别是什么？
Function Calling 是模型执行函数吗？
为什么不能把整个项目一次性塞给 GPT？
write_file 为什么危险？
run_command 为什么要白名单？
什么是 agent loop？
RAG 为什么能减少幻觉？
MCP、Tool Calling、Skills 大概是什么关系？
```

## 6. 每阶段学习日志模板

每完成一个小阶段，更新 `notes/learning-log.md`。

模板：

```markdown
## 日期

### 今天学了什么

### 我能用自己的话怎么解释

### 修改或新增了什么文件

### 运行了什么命令

### 遇到了什么错误

### 我现在还不懂什么

### 下一步是什么
```

写日志不是形式主义。它会变成以后面试时的复盘材料。

## 7. 如何指挥 Codex 学这门课

当你想继续学习时，可以直接对 Codex 说：

```text
请按 docs/course-plan.md 和 ROADMAP.md 带我继续。
我基础比较弱，请先解释本阶段概念，再给我一个最小实现任务。
不要一次做太多。完成后帮我更新 notes/learning-log.md。
```

当你想让 Codex 写代码时，可以说：

```text
请只实现当前阶段需要的最小代码。
写代码前先解释为什么需要这一步。
如果涉及文件写入或命令执行，先说明风险和验证方式。
```

当你想准备面试时，可以说：

```text
请根据当前项目，帮我整理本阶段能写进简历的项目描述。
再模拟面试官问 5 个追问，并给出适合初学者理解的回答。
```

## 8. GitHub 同步约定

以后这个课程项目要同步到：

```text
https://github.com/CheeseKirby/miniagent
```

同步原则：

```text
每完成一个阶段，先本地验证，再提交。
提交信息要写清楚学了什么，而不是只写 update。
同步前先检查是否有 API key、.env、临时文件、备份文件。
不要把个人密钥、聊天记录、无关缓存推到 GitHub。
```

推荐提交信息格式：

```text
docs: add beginner-friendly course plan
lesson: implement minimal gpt cli
lesson: add read_file tool with path guard
notes: update learning log for tool calling
```

如果当前目录还不是 Git 仓库，可以在确认后执行：

```powershell
git init
git remote add origin https://github.com/CheeseKirby/miniagent.git
git status
```

以后同步时通常执行：

```powershell
git status
git add README.md ROADMAP.md AGENTS.md docs notes prompts prototype
git commit -m "docs: add beginner-friendly AI agent course plan"
git push -u origin main
```

注意：

```text
当前环境里这个目录暂时没有 .git，所以本次只记录同步约定，不自动推送。
真正 push 前，需要确认 GitHub 仓库权限、分支名和是否已有远程内容。
```

## 9. 当前建议的下一步

下一步不要马上写 Agent。

建议先做：

```text
第 0 阶段：用自己的话解释这个项目。
第 1 阶段：写一个最小 Python 命令行程序。
```

等这两步稳了，再进入 GPT API。
