# AI Agent 学习课程大纲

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
../myclaude/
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
2. 能在 myclaude/ 中写出一个 mini Claude Code / mini Codex 原型。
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
在 myclaude/prototype/ 中写一个 hello.py。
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
myclaude/prototype/main.py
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
只能读取 myclaude/ 内的文本文件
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
只能写 myclaude/ 内的文件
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
如果需要写代码，只修改 myclaude/。
完成后帮我更新 class/notes/learning-log.md。
```

