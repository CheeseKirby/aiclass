# AI Agent 学习课程大纲

> 状态说明（2026-07-17）：本文是早期完整课程设计档案，其中阶段编号与后来实际执行的 0–8 阶段路线不同。
> 当前进度请查看 `../../ROADMAP.md`、`../learning-plan.md` 和 `../../notes/learning-log.md`；本文仅作历史归档。

这份大纲是课程入口。它回答三个问题：

```text
我要学什么？
按什么顺序学？
每个阶段怎样证明我学会了？
```

完整细节见：

```text
docs/course-plan.md
```

实践代码放在：

```text
../equation/
```

## 1. 学习者画像

本课程默认学习者：

```text
基础比较差
理解能力强
愿意一步一步动手
希望最终能把项目写进简历
```

因此课程前期会多讲：

```text
专业名词
基础概念
原理流程
为什么要这样设计
```

课程不会一开始就堆：

```text
LangChain
LangGraph
多 Agent
复杂 RAG
插件系统
Web UI
云部署
```

这些可以后面学。前期先把核心原理吃透。

## 2. 总目标

最终目标不是“看完一门课”，而是做出一套能证明能力的材料：

```text
1. 能解释 AI coding agent 的核心原理。
2. 能在 equation/ 中写出一个 mini Claude Code / mini Codex 原型。
3. 能展示 GitHub、学习日志、项目文档、运行截图或演示。
4. 能把项目写进简历，并回答面试追问。
```

一句话目标：

```text
从“听说过 Agent”变成“能解释、能实现、能演示、能求职表达”。
```

## 3. 课程主线

整门课围绕一条主线：

```text
先让 GPT 能聊天
再让 GPT 能请求工具
再让工具能读写项目
最后把工具串成安全的 mini coding agent
```

可以理解成：

```text
GPT API
-> tool calling
-> read_file / list_files / search_text
-> write_file / run_command
-> agent loop
-> sandbox / permission
-> RAG 和求职包装
```

## 4. 专业名词预备课

在写 Agent 前，先讲清楚这些词。

### 4.1 编程基础词

```text
程序：一组让电脑执行的指令。
变量：给数据起名字。
字符串：文本数据。
列表：一组有顺序的数据。
字典：一组 key-value 数据。
函数：把一段逻辑打包起来，方便重复调用。
参数：传给函数的数据。
返回值：函数执行后交回来的结果。
```

### 4.2 运行环境词

```text
终端 / 命令行：用文字命令操作电脑的地方。
当前目录：命令正在执行的位置。
相对路径：相对当前目录的路径。
绝对路径：从磁盘根位置开始的完整路径。
环境变量：程序运行时能读取的外部配置。
依赖包：别人写好的代码库，我们安装后可以使用。
```

### 4.3 API 和大模型词

```text
API：程序和另一个服务沟通的接口。
请求：程序发给服务的数据。
响应：服务返回给程序的数据。
API key：证明你有权限调用服务的密钥。
模型：负责生成回答的大语言模型。
message：发给模型的一条消息。
system / developer message：告诉模型应该如何表现的规则。
user message：用户输入的问题。
assistant message：模型返回的回答。
token：模型处理文本时的基本单位。
```

### 4.4 Agent 核心词

```text
Tool：工具，程序提供给模型请求使用的能力。
Tool calling：模型请求调用工具的过程。
Schema：工具参数说明书，告诉模型参数怎么填。
Tool result：工具执行后的结果。
Agent loop：模型反复“决定、调用工具、观察结果、继续”的循环。
Sandbox：限制 Agent 能操作什么，防止危险行为。
Permission：权限确认，比如写文件前询问用户。
```

### 4.5 RAG 相关词

```text
RAG：检索增强生成，先查资料，再让模型回答。
Chunk：把长文档切成小块。
Embedding：把文本变成向量，方便相似度搜索。
Vector database：存储和检索向量的数据库。
Retrieval：检索相关资料。
Rerank：对检索结果重新排序。
Citation：回答时给出资料来源。
Hallucination：模型编造看似合理但不真实的内容。
```

## 5. 阶段总览

建议学习周期：

```text
10 到 12 周
```

如果每天时间少，可以拉长到：

```text
12 到 16 周
```

阶段安排：

```text
第 0 阶段：概念地图
第 1 阶段：Python 和命令行补课
第 2 阶段：GPT API 最小聊天程序
第 3 阶段：Tool Calling 概念
第 4 阶段：read_file 工具
第 5 阶段：list_files 和 search_text 工具
第 6 阶段：真实 Tool Calling 接入
第 7 阶段：write_file 工具
第 8 阶段：run_command 工具
第 9 阶段：Agent Loop
第 10 阶段：安全、权限和日志
第 11 阶段：RAG 入门
第 12 阶段：求职包装
```

## 6. 阶段大纲

### 第 0 阶段：概念地图

目标：

```text
知道我们到底要做什么。
```

要理解：

```text
AI Agent
Coding Agent
Claude Code / Codex
GPT 是大脑，工具是手和眼睛
Python 程序负责真正执行动作
```

原理流程：

```text
用户提出任务
-> GPT 判断需要什么
-> Python 程序执行工具
-> GPT 根据结果继续
```

产物：

```text
class/notes/learning-log.md 中写一段“我理解的 AI coding agent”
```

验收问题：

```text
GPT 为什么不能自己读文件？
工具和模型分别负责什么？
为什么 coding agent 需要安全限制？
```

### 第 1 阶段：Python 和命令行补课

目标：

```text
补齐后面马上会用到的基础。
```

要理解：

```text
变量
字符串
字典
函数
if
for
命令行
文件路径
环境变量
```

实践任务：

```text
在 equation/prototype/ 中写一个 hello.py。
```

验收问题：

```text
input() 是什么？
print() 是什么？
def 定义的函数为什么有用？
```

### 第 2 阶段：GPT API 最小聊天程序

目标：

```text
让 Python 程序第一次调用 GPT。
```

要理解：

```text
API
API key
请求
响应
model
message
system / user / assistant
```

原理流程：

```text
用户输入
-> Python 程序
-> OpenAI API
-> GPT 模型
-> API 响应
-> 终端输出
```

实践任务：

```text
equation/prototype/main.py
```

验收问题：

```text
为什么 API key 不能写进代码？
messages 是什么？
为什么先做聊天程序，再做工具调用？
```

### 第 3 阶段：Tool Calling 概念

目标：

```text
理解模型如何请求程序调用工具。
```

要理解：

```text
tool
function
schema
arguments
tool call
tool result
JSON
```

原理流程：

```text
用户说：请读取 README.md
-> GPT 返回：我要调用 read_file，参数是 README.md
-> Python 执行 read_file
-> Python 把结果发回 GPT
-> GPT 根据结果回答
```

实践任务：

```text
先写一个假的 tool calling，例如 get_time()。
```

验收问题：

```text
Function Calling 是 GPT 自己执行函数吗？
为什么工具参数要结构化？
工具失败时应该返回什么？
```

### 第 4 阶段：read_file 工具

目标：

```text
让 Agent 有“眼睛”，能读取项目文件。
```

要理解：

```text
文件读取
路径检查
项目根目录
路径越界
异常处理
```

实践任务：

```text
实现 read_file(path)。
```

安全要求：

```text
只能读取 equation/ 内的文本文件
不能读取 .env
不能读取太大的文件
出错时返回清楚错误
```

验收问题：

```text
为什么 read_file 要限制目录？
什么是路径越界？
读文件失败时应该怎么告诉模型？
```

### 第 5 阶段：list_files 和 search_text 工具

目标：

```text
让 Agent 会找上下文。
```

要理解：

```text
上下文
上下文窗口
文件树
搜索
忽略目录
```

实践任务：

```text
实现 list_files()
实现 search_text(keyword)
```

要忽略：

```text
.git
.venv
venv
__pycache__
node_modules
dist
build
```

验收问题：

```text
为什么不能把整个项目一次性塞给 GPT？
list_files 和 search_text 分别解决什么问题？
```

### 第 6 阶段：真实 Tool Calling 接入

目标：

```text
把 GPT 和工具真正连起来。
```

要理解：

```text
tool schema
JSON schema
required
properties
tool_call_id
多轮消息
```

实践任务：

```text
把 read_file、list_files、search_text 接入真实 tool calling。
```

验收问题：

```text
工具定义为什么要写 schema？
工具结果为什么要再发回模型？
模型一次能不能请求多个工具？
```

### 第 7 阶段：write_file 工具

目标：

```text
让 Agent 能创建或修改文件。
```

要理解：

```text
写文件
覆盖
备份
diff
确认机制
```

实践任务：

```text
实现 write_file(path, content)。
```

安全要求：

```text
只能写 equation/ 内的文件
写入前提醒风险
必要时创建备份
不能写 .env
```

验收问题：

```text
为什么 write_file 比 read_file 危险？
为什么写文件前要看 diff 或备份？
```

### 第 8 阶段：run_command 工具

目标：

```text
让 Agent 能运行安全命令观察结果。
```

要理解：

```text
stdout
stderr
exit code
timeout
白名单
子进程
```

实践任务：

```text
实现 run_command(command)。
```

第一版只允许：

```text
python
pytest
git diff
```

验收问题：

```text
为什么不能让 AI 随便执行命令？
stdout、stderr、exit code 分别是什么？
timeout 解决什么风险？
```

### 第 9 阶段：Agent Loop

目标：

```text
把工具串成一个真正的小 Agent。
```

要理解：

```text
loop
state
history
observation
action
finish condition
```

原理流程：

```text
用户给任务
-> GPT 决定下一步
-> 调工具
-> 程序执行工具
-> GPT 观察结果
-> 继续或结束
```

实践任务：

```text
让 Agent 能解释项目结构、读取文件、搜索关键词、修改小文件、运行检查命令。
```

验收问题：

```text
Agent 和普通 Chatbot 的区别是什么？
Agent 怎么知道什么时候结束？
工具调用失败时 Agent 应该怎么办？
```

### 第 10 阶段：安全、权限和日志

目标：

```text
让项目从 demo 更接近工程。
```

要理解：

```text
sandbox
permission
human-in-the-loop
audit log
allowlist
denylist
```

实践任务：

```text
写文件前确认
运行命令前确认
记录每次工具调用日志
整理 docs/safety-notes.md
```

验收问题：

```text
什么操作必须让用户确认？
日志对排查问题有什么帮助？
sandbox 和 permission 有什么区别？
```

### 第 11 阶段：RAG 入门

目标：

```text
理解业务型 Agent 为什么要先查资料再回答。
```

要理解：

```text
RAG
chunk
embedding
retrieval
rerank
citation
hallucination
```

实践任务：

```text
先用 search_text 模拟一个最小知识库 Agent。
让它基于 class/docs/ 和项目文档回答课程问题。
```

验收问题：

```text
RAG 为什么能减少幻觉？
chunk 太大或太小有什么问题？
为什么回答要给来源？
```

### 第 12 阶段：求职包装

目标：

```text
把学习成果变成岗位竞争力。
```

要整理：

```text
GitHub README
项目架构说明
学习日志
安全设计说明
面试问答
简历项目描述
demo 截图或录屏
```

验收问题：

```text
这个项目解决了什么问题？
你为什么这样设计工具？
你怎么控制 Agent 的风险？
如果重新做一遍，你会改进什么？
```

## 7. 每周节奏建议

如果每天学习 1 到 2 小时：

```text
第 1 周：概念地图 + Python/命令行补课
第 2 周：GPT API + 命令行聊天程序
第 3 周：Tool Calling 概念 + 假工具调用
第 4 周：read_file、list_files、search_text
第 5 周：真实 tool calling
第 6 周：write_file + run_command
第 7 周：agent loop
第 8 周：安全、权限、日志
第 9 周：RAG 入门
第 10 周：项目整理、简历、面试
```

如果某一周没完全理解，可以停下来复盘。这个课程最重要的是：

```text
能用自己的话讲清楚
能运行一个最小版本
能知道下一步为什么要做
```

## 8. 每阶段固定交付物

每个阶段尽量交付：

```text
1. 一段简单概念解释
2. 一个最小可运行代码或文档产物
3. 一次运行记录
4. 一段学习日志
5. 三个自测问题
6. 一句面试表达
```

## 9. 如何让 Codex 带你继续

可以直接对 Codex 说：

```text
请按 class/docs/course-outline.md 带我学习下一阶段。
我基础比较差，但理解能力强。
请先解释专业名词和原理流程，再给我一个很小的实践任务。
如果需要写代码，只修改 equation/。
完成后帮我更新 class/notes/learning-log.md。
```

## 10. 新对话窗口启动提示词

以后你在新的 Codex / ChatGPT 对话窗口继续学习时，可以直接复制这段：

```text
我在学习一个 AI Agent 课程项目。

目录约定：
1. class/ 放课程内容、路线图、学习日志、提示词。
2. equation/ 放实践项目代码。

请先阅读：
1. class/docs/course-outline.md
2. class/ROADMAP.md
3. class/notes/learning-log.md
4. equation/README.md

然后判断我当前应该学习哪个阶段。

我的基础比较差，但理解能力强。
请按教学模式带我继续：
1. 先解释本阶段专业名词。
2. 再讲原理流程。
3. 再给一个很小的实践任务。
4. 如果需要写代码，只修改 equation/。
5. 完成后更新 class/notes/learning-log.md。
6. 不要一次加入多个阶段的功能。
```

如果你只想复习概念，可以用这段：

```text
请只按 class/docs/course-outline.md 的当前阶段给我讲概念。
不要写代码。
请用生活化例子解释，并问我 3 个检查理解的问题。
```

如果你要进入代码实践，可以用这段：

```text
请按 class/docs/course-outline.md 的当前阶段，在 equation/ 里实现最小实践任务。
写代码前先解释为什么需要这一步。
写完后告诉我怎么运行、怎么观察结果、下一步学什么。
```

## 11. 课程状态记录表

以后可以在这里标记进度。

状态说明：

```text
未开始：还没学。
学习中：正在理解概念或写最小代码。
已完成：能运行、能解释、已记录学习日志。
需复盘：做过但讲不清楚，需要回头补。
```

| 阶段 | 名称 | 状态 | 主要产物 |
| --- | --- | --- | --- |
| 第 0 阶段 | 概念地图 | 未开始 | learning-log 中的概念解释 |
| 第 1 阶段 | Python 和命令行补课 | 未开始 | equation/prototype/hello.py |
| 第 2 阶段 | GPT API 最小聊天程序 | 学习中 | equation/prototype/main.py |
| 第 3 阶段 | Tool Calling 概念 | 未开始 | 假工具调用 demo |
| 第 4 阶段 | read_file 工具 | 未开始 | read_file(path) |
| 第 5 阶段 | list_files 和 search_text | 未开始 | list_files() / search_text() |
| 第 6 阶段 | 真实 Tool Calling 接入 | 未开始 | 工具 schema + tool call loop |
| 第 7 阶段 | write_file 工具 | 未开始 | write_file(path, content) |
| 第 8 阶段 | run_command 工具 | 未开始 | run_command(command) |
| 第 9 阶段 | Agent Loop | 未开始 | 最小 coding agent loop |
| 第 10 阶段 | 安全、权限和日志 | 未开始 | safety-notes + tool log |
| 第 11 阶段 | RAG 入门 | 未开始 | 最小知识库 Agent |
| 第 12 阶段 | 求职包装 | 未开始 | 简历描述 + 面试问答 |

注意：

```text
第 2 阶段已经有 prototype/main.py 的初始版本。
但如果你还不能解释 API、message、环境变量，就仍然算“学习中”。
```

## 12. 每节课固定模板

每次正式学习一节课，都按这个模板推进。

### 12.1 开场

```text
今天学哪一阶段？
这个阶段解决什么问题？
它和上一阶段有什么关系？
```

### 12.2 名词解释

每个新名词都按这个格式讲：

```text
中文名：
英文名：
一句话解释：
生活化类比：
在本项目里的作用：
常见误解：
```

示例：

```text
中文名：工具调用
英文名：Tool Calling
一句话解释：模型请求程序帮它执行某个工具。
生活化类比：老师说“请你翻开书第 10 页”，真正翻书的是学生。
在本项目里的作用：让 GPT 能请求 read_file、search_text 等工具。
常见误解：不是 GPT 自己执行函数，而是程序执行函数。
```

### 12.3 原理流程

每节课都要画出文字流程，例如：

```text
输入
-> 处理
-> 调用
-> 返回
-> 输出
```

如果是 Agent 相关阶段，必须写清楚：

```text
模型做什么
程序做什么
工具做什么
用户需要确认什么
```

### 12.4 最小实践

实践任务必须小：

```text
只改必要文件
只做一个概念
先能跑通，再谈优化
```

不要一节课同时做：

```text
tool calling + 写文件 + 跑命令 + RAG
```

### 12.5 运行观察

每次都要写：

```text
运行什么命令
期望看到什么输出
如果报错，先看哪一行
```

### 12.6 学习日志

每节课结束后更新：

```text
class/notes/learning-log.md
```

必须记录：

```text
今天学了什么
我能用自己的话怎么解释
改了什么文件
运行了什么命令
遇到了什么错误
下一步是什么
```

## 13. 阶段完成标准

不要只用“代码写完了”判断完成。每个阶段必须同时满足三件事：

```text
1. 能运行。
2. 能解释。
3. 能记录。
```

具体标准：

```text
能运行：最小代码或文档产物存在，并能按说明执行或阅读。
能解释：你能用自己的话讲清楚这一阶段的 3 个核心问题。
能记录：class/notes/learning-log.md 已更新。
```

如果代码能跑，但你讲不清楚，就不算真正完成。

如果概念懂了，但没有留下文档或日志，也不算完整完成。

## 14. 文件地图

以后找资料时按这个顺序。

### 14.1 课程资料

```text
class/README.md
```

用途：

```text
课程入口，说明 class 和 equation 的关系。
```

```text
class/docs/course-outline.md
```

用途：

```text
课程总大纲。新对话窗口优先读它。
```

```text
class/ROADMAP.md
```

用途：

```text
判断当前阶段和下一步任务。
```

```text
class/docs/planning-phase.md
```

用途：

```text
开始写代码前，理解项目边界和核心概念。
```

```text
class/docs/course-plan.md
```

用途：

```text
更完整的求职课程计划。
```

```text
class/prompts/codex-prompts.md
```

用途：

```text
学习如何指挥 Codex/GPT。
```

```text
class/notes/learning-log.md
```

用途：

```text
记录每次学习过程。以后可以转成复盘文章和面试材料。
```

### 14.2 实践项目

```text
equation/README.md
```

用途：

```text
实践项目入口，说明如何安装依赖和运行当前程序。
```

```text
equation/requirements.txt
```

用途：

```text
记录 Python 依赖。
```

```text
equation/prototype/main.py
```

用途：

```text
当前 mini code agent 原型入口。
```

## 15. 学习过程中的红线

为了防止项目变乱，后续学习遵守这些红线：

```text
不要把课程文档写到 equation/。
不要把实践代码写到 class/。
不要把 API key 写进代码。
不要把 .env 提交到 GitHub。
不要跳过学习日志。
不要一次做多个阶段。
不要还没理解 tool calling 就上复杂框架。
```

如果 Codex 开始做太多，可以立刻打断：

```text
停一下。请回到当前阶段，只做最小任务。
先解释概念，不要继续扩展功能。
```

## 16. 课程完成后的能力证明

完成整套课程后，应当能整理出：

```text
1. GitHub 仓库：CheeseKirby/miniagent
2. 课程文档：class/docs/
3. 学习日志：class/notes/learning-log.md
4. 实践项目：equation/
5. 安全设计说明：class/docs/safety-notes.md
6. 面试问答：class/docs/interview-qa.md
7. 简历项目描述：class/docs/resume-project.md
8. 演示材料：截图、录屏或 README 动图
```

最终你要能对面试官说清：

```text
我不是只调用了一个现成框架。
我从 GPT API 开始，逐步实现了 tool calling、文件工具、命令工具和 agent loop。
我也考虑了路径限制、命令白名单、timeout、人工确认和日志。
```
