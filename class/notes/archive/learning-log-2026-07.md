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
equation/prototype/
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
后续课程文档在 class/ 里继续推进，原型代码在 equation/ 里继续推进。
```

## 2026-07-02：在 equation 创建实践项目并开始第 1 阶段

今天创建了实践项目工作目录：

```text
D:\git4admin\new claude\equation
```

以后课程文档、提示词和学习日志放在 `class/`。

实践项目代码放在 `equation/`。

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

## 2026-07-02：整理 class 和 equation 职责

今天把 `D:\git4admin\new claude` 下的内容重新整理成两个核心目录：

```text
class/     学习课程内容
equation/  学习实践项目
```

已经处理：

```text
1. class/ 保留 README.md、ROADMAP.md、AGENTS.md、docs/、notes/、prompts/。
2. equation/ 保留 README.md、AGENTS.md、requirements.txt、prototype/。
3. 把 equation/docs、equation/notes、equation/prompts 中的课程资料合并回 class/。
4. 删除重复的 class/prototype 和 equation/ROADMAP.md。
5. 清理 prototype/__pycache__ 和 _previous-root-entry 这类临时内容。
```

我能用自己的话怎么解释：

```text
以后先在 class/ 学概念、看路线、写学习日志。
真正写代码和运行命令时，再进入 equation/。
这样课程资料和实践项目不会混在一起。
```

下一步：

```text
按 class/docs/planning-phase.md 和 class/ROADMAP.md 继续学习。
如果需要写代码，只改 equation/ 下的实践项目。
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
git add .gitignore AGENTS.md README.md class equation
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
它会知道课程资料在 class/，实践代码在 equation/，并且知道应该按哪个阶段继续。
```

下一步：

```text
在新对话窗口复制 course-outline.md 的启动提示词，开始第 0 阶段学习。
```

## 2026-07-06：完成第 0 阶段概念地图

今天学习了：

```text
AI coding agent 的核心原理。
GPT、Python 程序、工具、文件操作、命令执行、agent loop 分别是什么。
```

我能用自己的话怎么解释：

```text
GPT 本身不能直接读取电脑里的 README.md。
它需要通过我们的程序获得授权和配置，再由程序去执行真实的文件读取。

如果把 GPT 比作大脑，那么 Python 程序和工具就像四肢。
GPT 负责判断下一步要做什么，Python 程序和工具负责真正执行动作。

做 coding agent 要先读取文件，再考虑修改和运行文件。
因为只有先看到文件内容，才知道应该怎么改、怎么运行。
而且读取的权限和风险更低，写文件和运行命令风险更高，需要更多安全限制。
```

今天没有修改实践代码。

运行了什么命令：

```text
Get-Content class/ROADMAP.md
Get-Content class/docs/planning-phase.md
Get-Content class/docs/course-outline.md
Get-Content class/notes/learning-log.md
Get-Content equation/prototype/main.py
```

遇到了什么错误：

```text
rg 在当前环境里运行被拒绝，所以改用 PowerShell 的 Get-Content 和 Get-ChildItem 查看文件。
```

阶段完成判断：

```text
第 0 阶段可以标记为已完成。
我已经能解释：GPT 是大脑，工具和 Python 程序是手和眼睛，agent loop 是反复判断、行动、观察、继续的循环。
```

下一步：

```text
进入第 1 阶段：Python 和命令行补课。
先做一个最小 hello.py，理解 input、print、def、变量、字符串和命令行运行方式。
```

## 2026-07-06：开始第 1 阶段 Python 和命令行补课

今天新增了：

```text
equation/prototype/hello.py
```

这个文件用来练习：

```text
print()：把内容显示到终端。
input()：从终端读取用户输入。
变量：给输入内容起名字。
def：定义一个可以重复调用的函数。
if：根据条件决定要不要使用默认名字。
```

今天运行了：

```text
"小明" | C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe prototype\hello.py
"Alex" | C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe prototype\hello.py
```

观察结果：

```text
hello.py 可以正常运行。
当前系统里没有普通的 python 或 py 命令，所以暂时使用 Codex 自带 Python 解释器运行。
PowerShell 管道传中文输入时出现了编码显示问题，但程序逻辑本身已经跑通。
```

下一步：

```text
用自己的话解释 input()、print()、def 分别是什么。
确认理解后，第 1 阶段可以继续往命令行和路径基础推进。
```

## 2026-07-06：确认第 1 阶段基础语法小练习

今天确认理解了：

```text
print() 是程序输出。
input() 是用户输入。
def 是定义函数。
```

我能用自己的话怎么解释：

```text
Python 程序可以通过 print() 把结果显示给用户。
也可以通过 input() 等用户输入内容。
如果一段逻辑以后可能重复使用，就可以用 def 定义成函数。
```

阶段判断：

```text
hello.py 这个小练习可以算完成。
第 1 阶段还需要继续理解命令行、当前目录、相对路径、绝对路径和环境变量。
```

下一步：

```text
继续学习命令行和路径基础。
```

## 2026-07-06：理解运行 Python 文件和相对路径

今天确认理解了：

```text
python prototype\hello.py 这条命令可以拆成两部分。
python 是调用 Python 解释器。
prototype\hello.py 是要运行的 Python 文件路径。
```

我能用自己的话怎么解释：

```text
运行 Python 文件时，终端会先启动 Python 解释器。
然后 Python 解释器读取指定的 .py 文件，并按代码顺序执行。

prototype\hello.py 是相对路径。
它会从当前目录出发找 prototype 文件夹，再找 hello.py 文件。

如果当前目录变了，同一个相对路径指向的位置也会变。
所以有时候同一条命令在一个目录能成功，在另一个目录会失败。
```

需要巩固的点：

```text
相对路径依赖当前目录。
绝对路径不依赖当前目录。
read_file(path) 以后不能随便读取任何绝对路径，因为这可能读到 .env、私钥、密码或其他个人文件。
```

下一步：

```text
进入第 1 阶段的主线任务：命令行 GPT 聊天工具。
重点理解 API、API key、环境变量、model、message、请求和响应。
```

## 2026-07-06：进入命令行 GPT 聊天工具

今天查看了：

```text
equation/requirements.txt
equation/README.md
equation/prototype/README.md
equation/prototype/main.py
```

当前 main.py 的目标：

```text
用户在终端输入一句话。
Python 程序把这句话发给 OpenAI Responses API。
GPT 返回回答。
Python 程序把回答打印到终端。
```

今天运行了：

```text
C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe prototype\main.py
```

观察结果：

```text
当前 Codex 自带 Python 环境缺少 openai 包。
程序输出：缺少 openai 包。请先运行：python -m pip install -r requirements.txt
```

今天理解的概念：

```text
requirements.txt 用来记录项目依赖。
openai 包是 Python 调用 OpenAI API 时需要安装的库。
OPENAI_API_KEY 不能写进代码，应该通过环境变量传给程序。
main.py 现在只是命令行聊天工具，还不是 coding agent。
```

下一步：

```text
先用自己的话解释 API、API key、环境变量、model、message、请求和响应。
理解后再安装依赖并尝试运行 main.py。
```

## 2026-07-07：理解依赖、API key 和请求 GPT

今天确认理解了：

```text
requirements.txt 是用来记录依赖的。
OPENAI_API_KEY 是用户保密信息，不能直接写进代码。
client.responses.create(...) 是向 GPT 发起请求，里面会选择模型，并把对话历史输入给模型。
```

我能用自己的话怎么解释：

```text
Python 项目如果需要别人写好的库，就把库名记录在 requirements.txt 里。
调用 OpenAI API 时需要 API key，但 API key 像密码一样敏感，不能写进 main.py。
真正请求 GPT 的地方是 client.responses.create(...)，程序会告诉 API 使用哪个模型，并发送当前对话历史。
```

下一步：

```text
继续理解 history、developer、user、assistant 这些 message 概念。
```

## 2026-07-07：理解 history 和 message role

今天确认理解了：

```text
history 是让 GPT 记住对话内容。
developer 代表开发者给模型的规则。
user 代表用户输入。
assistant 代表大模型扮演的 AI 助手。
assistant 的回答也要保存进 history，方便后续对话引用之前 GPT 自己说过的话。
```

我能用自己的话怎么解释：

```text
history 是聊天程序的记忆。
如果不保存历史，模型每次都只看到当前这一句话，就很难理解“刚才”“第二个”“继续”等上下文。
所以聊天程序通常会保存开发者规则、用户问题和助手回答。
```

下一步：

```text
检查运行 main.py 需要的环境：Python、openai 包、OPENAI_API_KEY 和 OPENAI_MODEL。
```

## 2026-07-07：安装 openai 依赖并检查 API key

今天检查了运行环境：

```text
python 命令已经可用。
当前普通 Python 版本是 Python 3.14.5。
py 命令不可用。
```

今天运行了：

```text
python -m pip show openai
python -m pip install -r requirements.txt
python prototype\main.py
```

观察结果：

```text
一开始普通 Python 环境里没有 openai 包。
运行 python -m pip install -r requirements.txt 后，成功安装 openai。
再次运行 prototype\main.py 后，程序提示缺少 OPENAI_API_KEY 环境变量。
```

我能用自己的话怎么解释：

```text
main.py 启动时会先检查 openai 包是否安装。
如果 openai 包存在，再检查环境变量 OPENAI_API_KEY 是否存在。
现在依赖已经装好，下一步需要在本机 PowerShell 里设置 OPENAI_API_KEY，程序才能真正请求 GPT。
```

下一步：

```text
学习如何安全设置 OPENAI_API_KEY。
不要把 API key 写进代码，也不要发到聊天窗口。
```

## 2026-07-07：支持中转 API 的 base_url

今天遇到的问题：

```text
当前没有 OpenAI 官方 API，只能使用中转 API。
如果只设置 OPENAI_API_KEY，程序默认会请求官方 OpenAI 地址，不一定适合中转服务。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

今天学到的概念：

```text
API key 负责证明调用权限。
base_url 负责告诉 SDK 请求哪个接口地址。
官方 API 可以只设置 OPENAI_API_KEY。
中转 API 通常需要同时设置 OPENAI_API_KEY、OPENAI_BASE_URL 和 OPENAI_MODEL。
```

现在 PowerShell 示例：

```powershell
$env:OPENAI_API_KEY="你的中转 key"
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
$env:OPENAI_MODEL="你的中转服务支持的模型名"
```

今天运行了：

```text
C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m py_compile prototype\main.py
```

观察结果：

```text
main.py 语法检查通过。
当前沙箱里普通 python 命令和本机 Python 路径执行不稳定，所以这次没有真实请求中转 API。
```

下一步：

```text
在本机 PowerShell 中设置中转 key、base_url 和模型名后，再运行 prototype\main.py。
如果中转服务不支持 Responses API，后续再把代码改成 Chat Completions 兼容模式。
```

## 2026-07-07：增加中转 API 的 Chat Completions 兼容模式

今天继续处理的问题：

```text
很多中转服务虽然兼容 OpenAI SDK，但不一定支持 Responses API。
它们更常见的是支持 Chat Completions，也就是 /v1/chat/completions。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

新增环境变量：

```text
OPENAI_API_STYLE
```

它的作用：

```text
responses：默认模式，使用 client.responses.create(...)。
chat：兼容模式，使用 client.chat.completions.create(...)。
```

现在中转服务可以这样设置：

```powershell
$env:OPENAI_API_KEY="你的中转 key"
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
$env:OPENAI_MODEL="你的中转服务支持的模型名"
$env:OPENAI_API_STYLE="chat"
```

我能用自己的话怎么解释：

```text
API key 说明我是谁、有没有权限。
base_url 说明请求发到哪里。
model 说明我要用哪个模型。
api_style 说明使用哪种接口格式。

如果中转服务支持 /v1/responses，就可以用默认 responses。
如果中转服务只支持 /v1/chat/completions，就设置 OPENAI_API_STYLE="chat"。
```

今天运行了：

```text
C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m py_compile prototype\main.py
```

观察结果：

```text
main.py 语法检查通过。
当前沙箱可以执行 Codex 自带 Python，但这个 Python 环境没有安装 openai 包。
本机 Python 路径存在，但沙箱里执行时被拒绝。
所以这次只完成语法验证，没有真实请求中转 API。
```

下一步：

```text
在自己的 PowerShell 窗口里设置中转服务给的 key、base_url、model 和 OPENAI_API_STYLE。
然后运行 prototype\main.py，观察能否进入聊天。
```

## 2026-07-09：确认中转 API 配置理解

今天确认理解了：

```text
OPENAI_BASE_URL 用来说明请求要发到哪个服务地址。
中转 key 可以放进 OPENAI_API_KEY，因为代码只是从这个环境变量读取调用凭证。
真正是否能调用成功，取决于 key、base_url、model 和接口格式是否互相匹配。
```

补充理解：

```text
如果中转服务不支持 /v1/responses，就把 OPENAI_API_STYLE 设置成 chat。
chat 模式使用的是更常见的 /v1/chat/completions 兼容接口。
```

我能用自己的话怎么解释：

```text
OPENAI_API_KEY 这个名字不代表只能放官方 OpenAI key。
在这个项目里，它表示“当前服务商给我的调用凭证”。

OPENAI_BASE_URL 表示“我要把请求发给哪个 API 服务”。
OPENAI_MODEL 表示“我要调用这个服务里的哪个模型”。
OPENAI_API_STYLE 表示“这个服务支持哪种接口格式”。
```

下一步：

```text
在本机 PowerShell 中设置中转 API 的 key、base_url、model 和 OPENAI_API_STYLE="chat"。
然后运行 prototype\main.py，验证命令行聊天工具是否可以真正和模型对话。
```

## 2026-07-09：排查 Your request was blocked

今天遇到的问题：

```text
运行 prototype\main.py 请求中转 API 时，程序提示：
调用 GPT 失败：Your request was blocked.
```

我能用自己的话怎么解释：

```text
这个错误说明程序已经把请求发出去了。
它不是 Python 语法错误，也不是缺少 openai 包。
更可能是中转服务、网关或服务商策略把请求拦截了。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

新增内容：

```text
main.py 现在会打印更清楚的错误诊断信息。
如果错误里出现 blocked，会提示优先检查 OPENAI_BASE_URL、OPENAI_MODEL、OPENAI_API_STYLE 是否匹配。
README 里补充了 Your request was blocked 的排查顺序。
```

今天运行了：

```text
C:\Users\Administrator\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m py_compile prototype\main.py
```

观察结果：

```text
main.py 语法检查通过。
```

下一步：

```text
在本机 PowerShell 中确认：
1. OPENAI_API_STYLE 是否为 chat。
2. OPENAI_BASE_URL 是否是中转服务的 API 地址，通常以 /v1 结尾。
3. OPENAI_MODEL 是否是中转服务后台明确支持的模型名。
4. 中转服务后台是否有余额、额度、模型权限或 IP 限制。
```

## 2026-07-09：进入第 2 阶段 read_file

今天决定：

```text
先把中转 API 的 Your request was blocked 问题放一边。
继续学习不依赖联网的第 2 阶段：read_file 文件读取工具。
```

今天学习的概念：

```text
read_file 是 Agent 的“眼睛”。
GPT 本身不能直接读电脑文件。
真正读取文件的是 Python 程序。
以后 GPT 只能请求 read_file，程序执行后再把结果返回给 GPT。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

新增能力：

```text
read_file(path)
```

安全限制：

```text
只能读取 equation/ 项目目录里的文件。
不能读取 .env。
不能读取太大的文件。
当前只支持 UTF-8 文本文件。
```

为了本地测试，新增了命令：

```powershell
python prototype\main.py --read-file README.md
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --read-file README.md
python prototype\main.py --read-file ..\class\ROADMAP.md
python prototype\main.py --read-file .env
```

观察结果：

```text
main.py 语法检查通过。
读取 README.md 成功。
读取 ..\class\ROADMAP.md 被拒绝，提示只能读取当前项目目录里的文件。
读取 .env 被拒绝，提示不允许读取敏感文件。
```

我能用自己的话怎么解释：

```text
read_file 不是让 GPT 自己读文件。
它是 Python 程序提供的一个工具函数。
这个工具必须有边界，只能读取当前实践项目内的安全文本文件。
这样后面接入 tool calling 时，GPT 即使请求读文件，也不能越界读取私人文件或密钥。
```

下一步：

```text
先确认我能解释 read_file、路径限制和工具结果为什么要返回给 GPT。
确认后再进入第 3 阶段：list_files 和 search_text。
```

## 2026-07-09：确认第 2 阶段 read_file 理解

今天确认理解了：

```text
真正执行 read_file(path) 的是 Python 程序，不是 GPT。
read_file 不能随便读取 D:\ 下的任意文件，因为有些路径会越界，有些文件可能包含敏感信息。
Python 读完文件后，必须把内容返回给 GPT，否则 GPT 仍然不知道文件里写了什么。
```

阶段判断：

```text
第 2 阶段 read_file 可以算完成。
```

下一步：

```text
进入第 3 阶段：list_files 和 search_text。
学习为什么 coding agent 需要先找项目结构和搜索上下文。
```

## 2026-07-09：进入第 3 阶段 list_files 和 search_text

今天学习的概念：

```text
coding agent 不能一开始把整个项目都塞给 GPT。
因为项目可能很大，模型上下文有限，传太多内容会慢、贵、混乱。
所以 agent 需要先列文件，再搜索关键词，找到相关上下文后再读取具体文件。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

新增能力：

```text
list_files()
search_text(keyword)
```

为了本地测试，新增了命令：

```powershell
python prototype\main.py --list-files
python prototype\main.py --search-text read_file
```

忽略目录：

```text
.git
.venv
venv
__pycache__
node_modules
dist
build
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --list-files
python prototype\main.py --search-text read_file
python prototype\main.py --search-text definitely-not-in-this-project
```

观察结果：

```text
main.py 语法检查通过。
--list-files 能列出 equation/ 项目文件。
--search-text read_file 能返回匹配的文件路径和行号。
搜索不存在的关键词时，会提示没有找到关键词。
```

我能用自己的话怎么解释：

```text
list_files 像先看目录地图，帮助 agent 知道项目里有哪些文件。
search_text 像在项目里查关键词，帮助 agent 找到可能相关的代码位置。
有了这两个工具，agent 不需要盲目读取所有文件，而是可以先定位，再读取。
```

下一步：

```text
确认我能解释为什么不能把整个项目一次性塞给 GPT。
确认后，再进入第 4 阶段：把 read_file、list_files、search_text 接入真实 tool calling。
```

## 2026-07-09：确认第 3 阶段 list_files 和 search_text 理解

今天确认理解了：

```text
不能把整个项目一次性发给 GPT，因为项目文件内容可能太多，会超过上下文限制，也会让 GPT 找不到重点。
list_files() 是列出项目里有哪些文件。
read_file(path) 是读取指定文件的内容。
search_text(keyword) 是查找关键词和重点内容出现的位置。
```

阶段判断：

```text
第 3 阶段 list_files 和 search_text 可以算完成。
```

下一步：

```text
进入第 4 阶段：让 GPT 能请求工具。
先理解 tool schema、tool call、tool result 和工具分发，再考虑接入真实 API。
```

## 2026-07-09：进入第 4 阶段离线工具分发

今天确认理解了：

```text
tool call 不是 GPT 真正执行工具，而是 GPT 请求 Python 执行工具。
tool result 是工具执行后返回的结果。
tool dispatch 是 Python 收到工具名和参数后，选择对应工具函数来执行。
```

今天的学习要求：

```text
后续课程要尽量给出具体的示例代码文件和位置。
学习时要知道每个概念在项目代码里是怎么实现的。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
parse_tool_arguments(items)：解析命令行传入的 key=value 工具参数。
dispatch_tool(tool_name, arguments)：根据工具名分发到 list_files、read_file 或 search_text。
main()：识别 --tool 命令，调用 dispatch_tool，并打印 tool result。
```

新增本地测试命令：

```powershell
python prototype\main.py --tool list_files
python prototype\main.py --tool read_file path=README.md
python prototype\main.py --tool search_text keyword=read_file
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --tool list_files
python prototype\main.py --tool read_file path=README.md
python prototype\main.py --tool search_text keyword=read_file
python prototype\main.py --tool unknown_tool
python prototype\main.py --tool read_file
```

观察结果：

```text
main.py 语法检查通过。
--tool list_files 能调用 list_files() 并返回文件列表。
--tool read_file path=README.md 能调用 read_file("README.md") 并返回文件内容。
--tool search_text keyword=read_file 能调用 search_text("read_file") 并返回匹配位置。
未知工具会返回错误：未知工具。
read_file 缺少 path 参数时，会返回错误：read_file 需要 path 参数。
```

我能用自己的话怎么解释：

```text
离线工具分发是在模拟真实 tool calling。
真实情况下，tool_name 和 arguments 由 GPT 返回。
现在为了不依赖 API，我们先用命令行手动输入 tool_name 和 key=value 参数。
Python 收到后通过 dispatch_tool 找到对应函数，执行后把结果打印出来。
```

下一步：

```text
理解 tool schema 是什么。
下一步可以在 main.py 里写出 read_file、list_files、search_text 的工具说明书，为真实 tool calling 做准备。
```

## 2026-07-09：实现 tool schema 工具说明书

今天继续第 4 阶段：

```text
把 read_file、list_files、search_text 写成工具说明书。
```

今天学习的概念：

```text
dispatch_tool 是给 Python 程序看的，用来决定实际执行哪个函数。
tool schema 是给 GPT 看的，用来告诉 GPT 有哪些工具、工具用途是什么、参数应该怎么填。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
TOOL_SCHEMAS：保存 list_files、read_file、search_text 的工具说明书。
show_tool_schemas()：把 TOOL_SCHEMAS 打印成 JSON，方便学习和检查。
main()：识别 --show-tools 命令并打印工具说明书。
```

新增本地测试命令：

```powershell
python prototype\main.py --show-tools
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --show-tools
python prototype\main.py --tool read_file path=README.md
python prototype\main.py --tool search_text keyword=TOOL_SCHEMAS
```

观察结果：

```text
main.py 语法检查通过。
--show-tools 能打印 JSON 格式的工具说明书。
工具说明书里包含 list_files、read_file、search_text。
read_file 的 schema 说明它需要 path 参数。
search_text 的 schema 说明它需要 keyword 参数。
原来的 --tool 工具分发仍然可以正常使用。
```

我能用自己的话怎么解释：

```text
tool schema 像工具菜单。
它不是工具执行结果，也不是工具本身。
它只是告诉 GPT：你可以点哪些工具，每个工具要填什么参数。

真正执行工具的仍然是 Python 程序里的 dispatch_tool。
```

下一步：

```text
确认我能解释 tool schema 和 dispatch_tool 的区别。
之后再学习真实 tool calling 的请求流程。
```

## 2026-07-09：确认 tool schema 和 dispatch_tool 理解

今天确认理解了：

```text
TOOL_SCHEMAS 是给 GPT 看的。
dispatch_tool 是实际分发执行工具的 Python 代码。
read_file 的 schema 里必须写 path 是必填参数，因为没有 path 就不知道要读取哪个文件。
```

阶段判断：

```text
第 4 阶段的 tool schema 和离线工具分发概念已经理解。
```

下一步：

```text
继续把真实 tool calling 的数据形状做成离线示例。
```

## 2026-07-09：用 JSON 文件模拟 GPT 返回的 tool call

今天学习的概念：

```text
真实 tool calling 里，GPT 返回的不是普通文本，而是结构化的工具调用请求。
这个请求里至少要包含工具名 name 和参数 arguments。
Python 程序拿到这个结构后，再调用 dispatch_tool 执行工具。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
equation/prototype/examples/tool-call-readme.json
equation/prototype/examples/tool-call-search.json
```

具体代码位置：

```text
equation/prototype/main.py
run_tool_call(tool_call)：执行一个 JSON 形式的 tool call。
run_tool_call_file(path)：读取 tool call JSON 文件，再调用 run_tool_call。
main()：识别 --tool-call-file 命令。
```

示例文件：

```text
prototype/examples/tool-call-readme.json
prototype/examples/tool-call-search.json
```

新增本地测试命令：

```powershell
python prototype\main.py --tool-call-file prototype\examples\tool-call-readme.json
python prototype\main.py --tool-call-file prototype\examples\tool-call-search.json
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --tool-call-file prototype\examples\tool-call-readme.json
python prototype\main.py --tool-call-file prototype\examples\tool-call-search.json
python prototype\main.py --show-tools
```

观察结果：

```text
main.py 语法检查通过。
tool-call-readme.json 能触发 read_file 并读取 README.md。
tool-call-search.json 能触发 search_text 并搜索 TOOL_SCHEMAS。
--show-tools 仍然能打印工具说明书。
```

我能用自己的话怎么解释：

```text
TOOL_SCHEMAS 是提前给 GPT 看的工具菜单。
tool call 是 GPT 选中某个工具后发回来的结构化请求。
dispatch_tool 是 Python 根据这个请求真正执行工具的地方。
tool result 是执行后的结果，后续要再发回 GPT。
```

下一步：

```text
学习真实 tool calling 的完整循环：
用户问题 -> GPT 选择工具 -> Python 执行工具 -> Python 把 tool result 发回 GPT -> GPT 总结回答。
```

## 2026-07-09：实现 tool result 结构化示例

今天确认理解了：

```text
tool-call-readme.json 里的 "name": "read_file" 表示工具名是 read_file。
"arguments": {"path": "README.md"} 表示 read_file 需要的 path 参数是 README.md。
run_tool_call(tool_call) 最后还要调用 dispatch_tool(...)，因为真正调用 Python 工具函数的是 dispatch_tool。
```

今天继续实现：

```text
把工具调用和工具执行结果包装成结构化 tool result。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
build_tool_result(tool_call)：返回包含 tool_call 和 result 的字典。
run_tool_result_file(path)：读取 tool call JSON 文件，执行工具，并输出结构化 tool result。
main()：识别 --tool-result-file 命令。
```

新增本地测试命令：

```powershell
python prototype\main.py --tool-result-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-result-file prototype\examples\tool-call-readme.json
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --tool-result-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-result-file prototype\examples\tool-call-readme.json
```

观察结果：

```text
main.py 语法检查通过。
--tool-result-file 会输出 JSON。
输出里包含原始 tool_call。
输出里也包含工具执行后的 result。
```

我能用自己的话怎么解释：

```text
tool call 是 GPT 发来的工具调用请求。
tool result 是 Python 执行工具后，要发回 GPT 的结果。
真实 agent loop 里，GPT 不是只发一次请求就结束。
它会看到 tool result，然后继续决定下一步或总结回答。
```

下一步：

```text
学习如何把 tool result 放回对话历史。
这一步是从“单次工具调用”走向“agent loop”的关键。
```

## 2026-07-09：把 tool result 放回对话历史

今天确认理解了：

```text
tool result 里保留原始 tool_call，是为了保留调用工具的信息。
result 字段里放的是执行工具后返回的结果。
如果 Python 执行工具后不把 tool result 发回 GPT，GPT 就不知道执行工具后的信息。
```

今天继续实现：

```text
把用户问题、assistant 的 tool call、tool 的 result 放进一个离线对话历史。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
build_tool_history(tool_call)：把用户问题、tool call 和 tool result 组成 history。
run_tool_history_file(path)：读取 tool call JSON 文件，并输出离线 history。
main()：识别 --tool-history-file 命令。
```

新增本地测试命令：

```powershell
python prototype\main.py --tool-history-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-history-file prototype\examples\tool-call-readme.json
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --tool-history-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-history-file prototype\examples\tool-call-readme.json
```

观察结果：

```text
main.py 语法检查通过。
--tool-history-file 会输出 JSON 列表。
列表里先有 user 消息。
然后有 assistant 的 tool_call。
最后有 tool 的执行结果 content。
```

我能用自己的话怎么解释：

```text
tool result 不是给 Python 自己看的终点。
它要被放回对话历史，让 GPT 在下一轮能看到工具执行结果。
这样 GPT 才能根据真实文件内容或搜索结果继续判断或总结回答。
```

下一步：

```text
学习最小 agent loop 的形状。
先继续用离线方式模拟：用户任务 -> tool call -> tool result -> final answer。
```

## 2026-07-09：实现离线 agent loop 示例

今天确认理解了：

```text
在 build_tool_history 里，role: "tool" 这一条消息代表工具名和工具运行结果。
tool 消息要放进 history，因为不放进去，GPT 就无法把“对话 -> 调用工具 -> 返回结果”的内容放入上下文和短期记忆。
离线 history 和真正 agent loop 还差真实 LLM 这一步：把包含 tool result 的 history 再发给模型，让模型基于工具结果生成最终回答。
```

今天继续实现：

```text
用 Python 模板模拟最小 agent loop 的最终回答。
```

注意：

```text
这个 final answer 是离线模拟，不是真 GPT 生成。
真正接入 LLM 后，最后一条 assistant 消息应该由模型根据 tool result 生成。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
build_offline_final_answer(tool_result)：用 Python 模板模拟最终回答。
build_offline_agent_history(tool_call)：把 final answer 也放进 history。
run_offline_agent_file(path)：读取 tool call JSON，并输出离线 agent loop 示例。
main()：识别 --offline-agent-file 命令。
```

新增本地测试命令：

```powershell
python prototype\main.py --offline-agent-file prototype\examples\tool-call-search.json
python prototype\main.py --offline-agent-file prototype\examples\tool-call-readme.json
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --offline-agent-file prototype\examples\tool-call-search.json
python prototype\main.py --offline-agent-file prototype\examples\tool-call-readme.json
```

观察结果：

```text
main.py 语法检查通过。
--offline-agent-file 会输出 JSON 列表。
列表里包含 user 任务。
列表里包含 assistant 的 tool_call。
列表里包含 tool 的执行结果。
列表最后包含 assistant 的离线模拟最终回答。
```

我能用自己的话怎么解释：

```text
离线 agent loop 是为了先理解结构。
现在的最后回答是 Python 模板写出来的。
未来接入真实 LLM 后，程序会把带有 tool result 的 history 再发给模型，由模型生成真正的最终回答。
```

下一步：

```text
确认我能解释离线 agent loop 和真实 agent loop 的区别。
确认后，第 4 阶段的离线学习部分可以算完成。
```

## 2026-07-09：接入 Chat Completions 工具调用入口

今天确认理解了：

```text
--offline-agent-file 输出的最后一条 assistant 消息不是真 GPT 生成，而是 Python 模板模拟出来的。
离线 agent loop 和真实 agent loop 最大区别是：真实 agent loop 会让 LLM 根据 TOOL_SCHEMAS 选择工具，并在看到 tool result 后生成最终回答。
Python 程序负责把工具说明书提供给 LLM、执行 LLM 选出的工具、返回工具结果、维护 history。
```

需要修正的理解：

```text
不是 Python 根据 schema 选工具。
schema 是给 LLM 看的。
LLM 根据 schema 选择工具。
Python 根据 LLM 返回的 tool call 执行工具。
```

今天继续实现：

```text
新增真实 Chat Completions 工具调用入口。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
to_chat_tools()：把 TOOL_SCHEMAS 转成 Chat Completions tools 格式。
parse_tool_call_arguments(raw_arguments)：解析 LLM 返回的工具参数 JSON。
ask_gpt_with_tools(client, model, user_text)：把工具说明书发给 LLM，让 LLM 选择工具，Python 执行工具后再把 tool result 发回 LLM。
run_agent_chat(user_text)：运行真实 Chat Completions 工具调用入口。
main()：识别 --agent-chat 命令。
```

新增运行命令：

```powershell
python prototype\main.py --agent-chat "请先列出项目文件，再说明这个项目是什么"
```

注意：

```text
这个命令需要可用的 OPENAI_API_KEY、OPENAI_BASE_URL、OPENAI_MODEL，并且 OPENAI_API_STYLE 要设置成 chat。
如果中转服务不支持 Chat Completions tools，仍然可能失败。
```

今天运行了：

```text
python -m py_compile prototype\main.py
$env:OPENAI_API_STYLE='responses'; python prototype\main.py --agent-chat "请列出项目文件"
python prototype\main.py --show-tools
```

观察结果：

```text
main.py 语法检查通过。
当 OPENAI_API_STYLE=responses 时，--agent-chat 会提示：真实工具调用入口目前只支持 OPENAI_API_STYLE="chat"。
--show-tools 仍然可以正常打印工具说明书。
```

我能用自己的话怎么解释：

```text
现在项目里已经有真实工具调用的代码入口。
但能不能跑通取决于中转 API 是否支持 Chat Completions tools。
离线命令用来学习结构，--agent-chat 用来连接真实 LLM。
```

下一步：

```text
确认我能解释 to_chat_tools、ask_gpt_with_tools 和 dispatch_tool 的关系。
如果 API 暂时跑不通，可以先进入第 5 阶段：write_file 工具。
```

## 2026-07-09：确认真实工具调用入口理解

今天确认理解了：

```text
to_chat_tools() 是把我们自己的 TOOL_SCHEMAS 转成 Chat Completions API 要的 tools 格式。
真实工具调用里，是 LLM 根据工具说明书选择工具，不是 Python 主动替 LLM 选择工具。
ask_gpt_with_tools() 执行工具后还要再次请求 LLM，是为了把 tool result 返回给 LLM，让 LLM 基于工具结果生成最终回答。
```

阶段判断：

```text
第 4 阶段的核心概念可以算完成。
真实 --agent-chat 入口已经写好，但能否跑通取决于中转服务是否支持 Chat Completions tools。
```

下一步：

```text
进入第 5 阶段：write_file 文件写入工具。
```

## 2026-07-09：进入第 5 阶段 write_file

今天学习的概念：

```text
write_file 是改变文件，比 read_file 更危险。
read_file 只是观察，write_file 会修改或创建文件。
所以 write_file 必须有路径限制、敏感文件限制、备份和差异输出。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
equation/prototype/examples/tool-call-write-demo.json
```

具体代码位置：

```text
equation/prototype/main.py
write_file(path, content)：写入 UTF-8 文本文件。
TOOL_SCHEMAS：新增 write_file 工具说明书，要求 path 和 content。
dispatch_tool(tool_name, arguments)：新增 write_file 分发。
main()：新增 --write-file 命令。
```

新增本地测试命令：

```powershell
python prototype\main.py --write-file prototype\examples\write-file-demo.txt "第 5 阶段：write_file 测试"
python prototype\main.py --read-file prototype\examples\write-file-demo.txt
python prototype\main.py --tool-call-file prototype\examples\tool-call-write-demo.json
```

安全限制：

```text
只能写入 equation/ 项目目录里的文件。
不能写入 .env。
已有文件写入前会创建 .bak 备份。
写入后会输出统一 diff，帮助查看变化。
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --write-file prototype\examples\write-file-demo.txt "第 5 阶段：write_file 测试"
python prototype\main.py --read-file prototype\examples\write-file-demo.txt
python prototype\main.py --write-file ..\class\bad.txt "不应该成功"
python prototype\main.py --write-file .env "SECRET=bad"
python prototype\main.py --show-tools
```

观察结果：

```text
main.py 语法检查通过。
写入 prototype\examples\write-file-demo.txt 成功。
已有文件写入前创建了 prototype\examples\write-file-demo.txt.bak。
写入后输出了 diff。
读取 write-file-demo.txt 能看到新内容。
越界写入 ..\class\bad.txt 被拒绝。
写入 .env 被拒绝。
--show-tools 中能看到 write_file 的 path 和 content 参数。
```

我能用自己的话怎么解释：

```text
write_file 是 Agent 的“手”，但这只手必须有边界。
它只能在当前实践项目里写文件，不能碰 .env。
如果覆盖已有文件，要先备份，再告诉用户写入前后发生了什么变化。
```

下一步：

```text
确认我能解释为什么 write_file 比 read_file 危险，以及为什么要备份和看 diff。
确认后再继续第 6 阶段：run_command。
```

## 2026-07-09：确认第 5 阶段 write_file 理解

今天确认理解了：

```text
write_file 可以改写文件内容，所以它比 read_file 风险更高。
写入前备份，是为了避免写入后发现有问题却无法恢复。
写入后显示 diff，是为了表明更改内容，方便查看前后变化。
```

我能用自己的话怎么解释：

```text
read_file 只是观察文件。
write_file 会真的改变文件，所以必须先限制路径，再避开 .env 这类敏感文件。
如果文件已经存在，先创建 .bak 备份。
写完后再显示 diff，让我知道程序到底改了什么。
```

阶段判断：

```text
第 5 阶段 write_file 可以算完成。
```

下一步：

```text
进入第 6 阶段：run_command 受限命令工具。
```

## 2026-07-09：进入第 6 阶段 run_command

今天学习的概念：

```text
run_command 是让 agent 能运行命令的工具。
它可以用来检查 Python 版本、做语法检查、运行测试、查看 git diff。
但它比 write_file 还危险，因为命令可能删除文件、读取敏感信息、启动长时间任务，甚至影响系统。
所以第一版必须有命令白名单和 timeout。
```

今天实践项目里已经有：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
equation/prototype/examples/tool-call-run-command.json
```

具体代码位置：

```text
equation/prototype/main.py
TOOL_SCHEMAS：第 87 行附近，新增 run_command 工具说明书，要求 command 参数。
split_command(command)：第 212 行附近，把命令字符串拆成参数列表。
is_allowed_command(parts)：第 228 行附近，检查命令是否在白名单内。
run_command(command)：第 249 行附近，运行受限命令并返回 command、exit code、stdout、stderr。
dispatch_tool(tool_name, arguments)：第 350 行附近，把 run_command 工具名分发到 run_command(command)。
main()：第 719 行附近，识别 --run-command 命令。
```

当前允许的命令范围：

```text
python --version
python -m py_compile ...
python prototype\...
pytest ...
git diff ...
```

当前拒绝的例子：

```text
cmd /c dir
python -c print(123)
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --run-command "python --version"
python prototype\main.py --run-command "python -m py_compile prototype\main.py"
python prototype\main.py --run-command "cmd /c dir"
python prototype\main.py --tool-call-file prototype\examples\tool-call-run-command.json
python prototype\main.py --show-tools | Select-String -Pattern 'run_command|command|stdout|stderr|exit code'
```

观察结果：

```text
main.py 语法检查通过。
python --version 能运行，exit code 是 0，stdout 里显示 Python 3.14.5，stderr 是空。
python -m py_compile prototype\main.py 能运行，exit code 是 0。
cmd /c dir 被拒绝，提示当前只允许 python、pytest、git diff 这几类命令。
tool-call-run-command.json 能触发 run_command，并返回 Python 版本。
--show-tools 里能看到 run_command 的工具说明书。
```

我能用自己的话怎么解释：

```text
run_command 是 agent 的“执行命令能力”。
它让程序不仅能读文件、改文件，还能运行检查命令来确认项目是否正常。
但是命令执行权限太大，所以不能把终端完全交给 AI。
第一版只允许少数安全命令，并且每次返回 stdout、stderr 和 exit code，方便判断命令是否成功。
```

下一步：

```text
确认我能解释 stdout、stderr、exit code、白名单和 timeout。
确认后进入第 7 阶段：形成最小 AI coding agent。
```

## 2026-07-13：确认第 6 阶段 run_command 理解

今天确认理解了：

```text
run_command 是让 Python 替我们在终端里运行一条命令。
命令成功运行时，可以通过 stdout 返回正常输出，例如 Python 版本 3.14.5。
白名单是限制 AI 执行终端命令，没有明确允许就拒绝。
timeout 是避免命令卡住，导致 AI 一直等待、整个程序都卡住。
```

我能用自己的话怎么解释：

```text
run_command 比 read_file 更危险，因为它不是只看文件，而是能让程序真的执行终端命令。
终端命令可能检查项目，也可能误删文件、读取敏感内容或一直运行不结束。
所以第一版必须先做白名单和 timeout。
```

阶段判断：

```text
第 6 阶段 run_command 可以算完成。
```

下一步：

```text
进入第 7 阶段：形成最小 AI coding agent。
重点理解：任务 -> 选择工具 -> 执行工具 -> 观察结果 -> 继续 -> 总结。
```

## 2026-07-13：进入第 7 阶段 mini agent loop

今天学习的概念：

```text
单个工具只能做一件事。
agent loop 是把多个工具串起来：
用户给任务 -> 程序选择下一步工具 -> 执行工具 -> 观察结果 -> 再选择下一步 -> 最后总结。
```

第 7 阶段先做了一个离线规则版：

```text
它不请求真实 GPT。
它用简单规则根据任务选择工具。
它的目的不是假装聪明，而是让我看懂 agent loop 的代码形状。
真实 LLM 版本仍然是 --agent-chat，但需要中转 API 支持 Chat Completions tools。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

今天新增的演示输出文件：

```text
equation/prototype/examples/mini-agent-demo.txt
```

具体代码位置：

```text
equation/prototype/main.py
add_tool_call(tool_calls, name, arguments)：第 503 行附近，向本次 agent 计划里加入一个工具调用。
choose_mini_agent_tool_calls(task)：第 509 行附近，根据用户任务选择工具调用顺序。
preview_text(text, max_chars=1200)：第 548 行附近，把太长的工具结果截断成预览。
describe_tool_call(tool_call)：第 555 行附近，用简单中文解释为什么调用这个工具。
build_mini_agent_final_answer(task, steps)：第 573 行附近，根据工具结果生成离线总结。
run_mini_agent(task)：第 601 行附近，真正执行“任务 -> 工具 -> 观察 -> 总结”的循环。
main()：第 839 行附近，识别 --mini-agent 命令。
```

新增本地测试命令：

```powershell
python prototype\main.py --mini-agent "解释这个项目"
python prototype\main.py --mini-agent "检查这个项目语法是否正常"
python prototype\main.py --mini-agent "创建一个 demo 文件"
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --mini-agent "解释这个项目"
python prototype\main.py --mini-agent "检查这个项目语法是否正常"
python prototype\main.py --mini-agent "创建一个 demo 文件"
```

观察结果：

```text
main.py 语法检查通过。
"解释这个项目" 会调用 list_files、read_file、read_file。
"检查这个项目语法是否正常" 会调用 list_files、read_file、read_file、run_command。
run_command 返回 exit code：0，说明 python -m py_compile prototype\main.py 成功。
"创建一个 demo 文件" 会调用 list_files、write_file、run_command。
write_file 创建了 prototype/examples/mini-agent-demo.txt。
```

我能用自己的话怎么解释：

```text
第 7 阶段不是发明新工具，而是把前面做过的工具连成一条工作流。
read_file、list_files、search_text、write_file、run_command 都是 agent 可以使用的动作。
agent loop 的关键是：每做完一步，都要看工具结果，再决定下一步。
```

下一步：

```text
理解 --mini-agent 的输出结构：
task 表示用户任务。
loop 表示循环流程。
steps 表示每一步工具调用和观察结果。
final_answer 表示最后总结。
确认理解后，再进入第 8 阶段：安全、日志、复盘和升级。
```

## 2026-07-13：为第 7 阶段加入真实 API trace 学习入口

今天的学习调整：

```text
用户希望第 7 阶段用真实 API 学 agent loop。
所以新增一个 --agent-chat-trace 入口，用来观察真实 LLM 如何选择工具。
```

离线版和真实 API 版的区别：

```text
--mini-agent 是 Python 规则选择工具。
--agent-chat-trace 是真实 LLM 根据 TOOL_SCHEMAS 选择工具。

两者都由 Python 执行工具。
两者都会把工具结果放回流程。
区别在于：谁来决定下一步调用什么工具。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
SYSTEM_INSTRUCTIONS：第 16 行附近，提醒模型遇到项目文件、代码内容或运行状态问题时先调用工具。
ask_gpt_with_tools_trace(client, model, user_text)：第 717 行附近，真实请求 LLM，并记录每一轮 tool call 和 tool result。
run_agent_chat_trace(user_text)：第 806 行附近，读取环境变量、创建 API client，并运行 trace。
main()：第 973 行附近，识别 --agent-chat-trace 命令。
```

新增真实 API 学习命令：

```powershell
$env:OPENAI_API_KEY="你的中转 key"
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
$env:OPENAI_MODEL="你的中转模型名"
$env:OPENAI_API_STYLE="chat"

python prototype\main.py --agent-chat-trace "请解释这个项目，必要时先读取 README.md"
python prototype\main.py --agent-chat-trace "请检查这个项目语法是否正常"
```

今天运行了：

```text
python -m pip show openai
python -m py_compile prototype\main.py
python prototype\main.py --agent-chat-trace "请解释这个项目，必要时先读取 README.md"
```

观察结果：

```text
当前 Python 已安装 openai 包，版本是 2.44.0。
main.py 语法检查通过。
当前 Codex 进程里没有 OPENAI_API_KEY、OPENAI_BASE_URL、OPENAI_MODEL、OPENAI_API_STYLE。
所以 --agent-chat-trace 返回了缺少 OPENAI_API_KEY 的 JSON 提示，没有真正发出请求。
```

看真实 trace 输出时要重点看：

```text
tools_sent_to_llm：Python 发给 LLM 的工具说明书列表。
rounds：真实 LLM 的多轮工具调用过程。
tool_calls：LLM 这轮选择了哪个工具、填了什么参数。
result_preview：Python 执行工具后的结果预览。
final_answer：LLM 看到工具结果后生成的最终回答。
```

下一步：

```text
在同一个 PowerShell 会话里设置中转 API 的环境变量。
再运行 --agent-chat-trace。
如果返回 blocked，说明请求到达了中转服务或网关，但被服务端策略拦截。
如果返回 tool_calls 和 final_answer，就可以继续分析真实 agent loop。
```

## 2026-07-13：观察真实 API trace 的最大轮数问题

今天用真实 API 看到了：

```text
task：请检查这个项目语法是否正常，必要时运行语法检查命令。
api_style：chat。
model：deepseek-v4-pro。
tools_sent_to_llm：list_files、read_file、search_text、write_file、run_command。
loop：用户任务 -> LLM 选择工具 -> Python 执行工具 -> tool result 回传 LLM -> LLM 继续或总结。
```

观察到的问题：

```text
真实 LLM 已经进入 tool calling 流程。
但是它在第 3 轮仍然准备继续行动：
hello.py 看起来语法没问题。
main.py 太大了无法直接读取，所以准备运行语法编译检查。

最后 final_answer 显示：达到最大工具调用轮数，已停止。
```

我能用自己的话怎么解释：

```text
这不是 tool calling 完全失败。
模型已经看到工具、选择工具、收到工具结果。
问题是模型还没来得及完成最后总结，程序就因为 max_steps 上限停下来了。

main.py 太大无法读取，是 read_file 的安全限制生效。
遇到大文件时，agent 不应该反复 read_file，而应该改用 search_text 或 run_command。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
.gitignore
```

具体代码位置：

```text
equation/prototype/main.py
SYSTEM_INSTRUCTIONS：第 16 行附近，新增“文件太大时改用 search_text 或 run_command”的提醒。
ask_gpt_with_tools(client, model, user_text)：第 667 行附近，默认 max_steps 从 4 调整为 10。
build_trace_max_steps_summary(trace)：第 718 行附近，到达最大轮数时，根据最后一次工具结果生成学习总结。
ask_gpt_with_tools_trace(client, model, user_text)：第 746 行附近，默认 max_steps 从 4 调整为 10，并输出 max_steps 字段。
```

额外安全处理：

```text
发现工作区有未跟踪文件 equation/api.txt。
没有读取该文件。
已把 api.txt 加入 .gitignore，避免以后误提交 API key 或中转凭证。
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --agent-chat-trace "请检查这个项目语法是否正常，必要时运行语法检查命令"
```

观察结果：

```text
main.py 语法检查通过。
当前 Codex 进程里没有 OPENAI_API_KEY，所以本地验证时 --agent-chat-trace 返回缺少 OPENAI_API_KEY 的 JSON 提示。
真实 API 需要在用户自己的 PowerShell 会话里设置环境变量后再运行。
```

下一步：

```text
重新运行真实 API trace。
重点看 max_steps 是否变成 10。
如果最后仍然达到最大轮数，就看 final_answer 里的学习观察和最后一次工具 result_preview。
如果 run_command 的 result_preview 里出现 exit code：0，就可以判断语法检查命令成功。
```

## 2026-07-13：让 API 配置通过 .env 持久生效

今天遇到的问题：

```text
PowerShell 里用 $env:OPENAI_API_KEY="..." 设置的环境变量，只在当前终端窗口有效。
关闭终端后，这些配置会失效。
```

今天学到的概念：

```text
$env:... 是临时环境变量。
.env 文件是项目本地配置文件，可以持续保存在电脑上。
程序启动时主动读取 .env，才能把里面的配置加载进 os.environ。
```

今天修改了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
ENV_FILE：第 11 行附近，指定配置文件位置为 equation/.env。
CONFIG_KEYS：第 15 行附近，列出需要检查的配置项。
clean_env_value(value)：第 26 行附近，去掉 .env 里值两侧的引号。
load_project_env()：第 33 行附近，读取 equation/.env，并写入 os.environ。
config_status()：第 66 行附近，输出配置状态，但不打印真实 API key。
main()：第 1022 行附近，程序启动时先调用 load_project_env()。
main()：第 1025 行附近，新增 --config-status 命令。
```

现在可以在 `equation/.env` 里写：

```text
OPENAI_API_KEY=你的中转 key
OPENAI_BASE_URL=https://你的中转地址/v1
OPENAI_MODEL=你的中转模型名
OPENAI_API_STYLE=chat
```

检查配置状态：

```powershell
python prototype\main.py --config-status
```

今天运行了：

```text
python -m py_compile prototype\main.py
python prototype\main.py --config-status
```

观察结果：

```text
main.py 语法检查通过。
当前还没有 equation/.env，所以 --config-status 显示 env_file_exists 为 false。
输出只显示 OPENAI_API_KEY 是 set 或 missing，不会显示真实 key。
```

安全注意：

```text
.env 已经被 .gitignore 忽略。
不要把 API key 写进 main.py。
不要把 .env 提交到 GitHub。
如果 PowerShell 里也设置了同名环境变量，PowerShell 里的值优先，.env 不会覆盖它。
```

下一步：

```text
在 equation/.env 中保存中转 API 配置。
运行 python prototype\main.py --config-status。
如果配置显示 set，再运行 --agent-chat-trace 继续真实 API 版 agent loop 学习。
```

## 2026-07-13：真实 API agent loop 跑通并做安全复盘

今天确认：

```text
equation/.env 已经被程序读取。
OPENAI_API_KEY、OPENAI_BASE_URL、OPENAI_API_STYLE 都显示 set。
OPENAI_MODEL 显示 deepseek-v4-pro。
```

今天运行了真实 API trace：

```powershell
python prototype\main.py --agent-chat-trace "请检查这个项目语法是否正常，必要时运行语法检查命令"
```

观察到的真实 agent loop：

```text
第 1 轮：LLM 调用 list_files，先查看项目文件。
第 2 轮：LLM 调用 read_file，尝试读取 prototype/main.py、prototype/hello.py、requirements.txt。
第 3 轮：main.py 因为超过 20000 字节无法直接读取，LLM 改用 run_command 运行语法检查。
第 3 轮：run_command 检查 prototype/main.py，exit code 为 0。
第 3 轮：run_command 检查 prototype/hello.py，exit code 为 0。
第 6 轮：LLM 生成 final_answer，总结两个 Python 文件语法检查都通过。
```

我能用自己的话怎么解释：

```text
这次不是离线规则模拟，而是真实 LLM 根据工具说明书选择工具。
LLM 先观察文件列表，再尝试读取文件。
当 main.py 太大不能直接读取时，它改用 run_command 运行 py_compile。
Python 程序真正执行工具，并把结果回传给 LLM。
LLM 根据 exit code：0 得出语法检查通过的结论。
```

真实 API 输出暴露的问题：

```text
1. list_files 一开始会列出 api.txt 文件名，虽然没有读取内容，但文件名也不应该暴露给 LLM。
2. LLM 第一次尝试了带 && 的命令，虽然 shell=False 没有执行 shell 连接符，但应该在白名单阶段提前拒绝。
3. search_text 之前会跳过超过 20000 字节的大文件，导致搜索 main.py 时容易漏掉结果。
```

今天修复了：

```text
equation/prototype/main.py
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
equation/prototype/main.py
MAX_SEARCH_RESULTS：第 13 行附近，限制 search_text 最多返回 80 条。
SENSITIVE_FILE_NAMES：第 17 行附近，把 api.txt 作为敏感文件名。
UNSAFE_COMMAND_TOKENS：第 18 行附近，列出不允许的 shell 连接和重定向符号。
is_sensitive_file(file_path)：第 180 行附近，统一判断 .env 和 api.txt 这类敏感文件。
is_allowed_command(parts)：第 295 行附近，提前拒绝 &&、||、;、|、>、<。
search_text(keyword)：第 380 行附近，改成逐行搜索文件，不再因为文件超过 20000 字节就跳过。
```

今天验证了：

```text
python -m py_compile prototype\main.py 通过。
python prototype\main.py --list-files 不再列出 api.txt 或 .env。
python prototype\main.py --read-file api.txt 会被拒绝。
python prototype\main.py --run-command "python -m py_compile prototype/hello.py && echo ok" 会被拒绝。
python prototype\main.py --search-text import 能搜到 prototype/main.py 里的 import 行。
```

阶段判断：

```text
第 7 阶段真实 API agent loop 已经跑通。
我们已经看到真实 LLM 完成：
任务 -> 选择工具 -> Python 执行工具 -> 工具结果回传 -> 继续选择工具 -> 最终总结。
```

下一步：

```text
用自己的话确认 agent loop、tool call、tool result、max_steps、白名单、安全文件过滤分别是什么。
确认理解后进入第 8 阶段：安全、日志、复盘和升级。
```

## 2026-07-13：完成第 7 阶段理解检查，进入第 8 阶段

我的回答：

```text
1. LLM 决定使用什么工具，Python 只负责执行工具。
2. read_file 读取 main.py 时超过大小限制，所以 LLM 改用 run_command 完成语法检查。
3. 过滤 .env 和 api.txt 是为了避免 API key、个人信息等敏感内容泄漏给 LLM 或日志。
```

补充理解：

```text
&& 是 shell 命令连接符，表示前一条命令成功后继续执行后一条命令。
如果白名单只检查开头的 python，就可能误以为整段输入只有一条安全命令。
因此程序在执行前拒绝 &&、||、;、|、>、<，避免一条获准命令夹带额外命令、管道或文件重定向。
shell=False 是第二层保护，但不能代替输入检查和白名单。
```

阶段判断：

```text
第 7 阶段已理解并完成。
开始第 8 阶段：复盘当前 agent 的安全权限、日志、测试、错误恢复和上下文压缩。
第一小节先学习命令权限边界和危险 shell 符号。
```

## 2026-07-13：第 8 阶段第一小节——命令权限边界

我的理解：

```text
不能只看命令是不是以 python 开头，因为后面可能通过连接符夹带白名单之外的命令。
shell=False 让 Python 直接启动指定程序，不把命令交给 PowerShell 或 cmd 解释。
危险符号检查会在运行前拒绝 &&、||、;、|、>、< 等输入。
白名单按具体操作授权，所以允许 git diff 不等于允许所有 Git 命令。
```

阶段判断：

```text
已理解 shell=False、危险符号检查和具体命令白名单是不同的安全层。
下一小节学习完整文件覆盖的风险，以及 patch 为什么更适合 coding agent。
```

## 2026-07-13：第 8 阶段第二小节——用 replace_text 做最小 patch

我的理解：

```text
如果 write_file 收到的 content 只有一个函数，原文件里的其他内容会被完整覆盖掉。
old_text 只有恰好找到 1 次，程序才能确定唯一修改位置。
patch 可以少读取、少修改、少出错，也能减少 LLM 使用的上下文、算力和时间。
```

本节实现了：

```text
replace_text(path, old_text, new_text)
```

它的规则是：

```text
只能修改 equation/ 项目目录里的文件。
不能修改 .env、api.txt 这类敏感文件。
只支持大小限制内的 UTF-8 文本文件。
old_text 不能为空，而且必须恰好匹配 1 次。
匹配 0 次或多次时拒绝修改，原文件保持不变。
成功修改前创建 .bak 备份，修改后返回 unified diff。
```

本节修改或新增：

```text
equation/prototype/main.py
equation/tests/test_replace_text.py
equation/prototype/examples/replace-text-demo.txt
equation/prototype/examples/tool-call-replace-text.json
equation/README.md
equation/prototype/README.md
```

具体代码位置：

```text
TOOL_SCHEMAS 里的 replace_text：equation/prototype/main.py 第 149 行附近。
replace_text(path, old_text, new_text)：第 303 行附近。
dispatch_tool(...) 的 replace_text 分支：第 538 行附近。
describe_tool_call(...) 的 replace_text 说明：第 742 行附近。
--replace-text 命令行入口：第 1198 行附近。
ReplaceTextTests：equation/tests/test_replace_text.py 第 9 行附近。
```

本节验证了：

```text
第一次运行测试时，7 个测试因为 replace_text 尚不存在而失败，确认 TDD 红灯有效。
实现后扩充到 11 个测试，全部通过。
replace_text 函数可执行行覆盖率为 81.4%。
python -m py_compile prototype/main.py 通过。
--show-tools 输出中包含 replace_text、old_text、new_text。
真实命令行替换只改变目标短语，示例文件第二行保持不变。
重复同一 tool call 时，因为 old_text 已不存在而拒绝修改。
示例文件验证后已恢复到“等待局部修改”，可以继续练习。
```

Git 记录：

```text
8baa9d8 test: add replace_text safety cases
这个提交只记录 TDD 红灯测试，没有包含工作区中原有的其他未提交修改。
功能实现暂未单独提交，因为 main.py 和 README 在本节开始前已有重叠的未提交课程修改，不能安全地只提交本节部分。
```

下一步：

```text
理解 replace_text 的 schema、唯一匹配检查、备份、diff 和工具分发。
然后进入第 8 阶段下一小节：结构化日志，让每轮 tool call 和 tool result 更容易追踪和排错。
```

## 2026-07-13：完成 replace_text 理解检查，开始结构化日志

我的回答：

```text
1. replace_text 需要 path、old_text、new_text 三个参数。
2. 匹配次数不对时无法确定正确修改位置，继续执行可能改不到或改错内容。
3. 如果 schema 中有 replace_text，但 dispatch_tool 没有对应分支，Python 收到请求后不知道怎样执行。
```

阶段判断：

```text
已经理解工具 schema、工具参数、唯一匹配检查和 Python 工具分发之间的关系。
开始学习结构化日志：用固定字段记录 agent、LLM、tool call、tool result 和错误事件。
```

## 2026-07-13：第 8 阶段第三小节——结构化 JSONL 日志

我的理解：

```text
JSONL 每一行都是独立 JSON 对象，可以边运行边追加；程序中途停止时，已经写完的行仍可读取。
write_file.content、replace_text.old_text 和 new_text 可能包含敏感信息，不能原样写入日志。
run_id 区分一次完整用户任务，round 区分这次 agent loop 的第几轮。
```

本节实现了：

```text
日志位置：equation/logs/agent-events.jsonl
日志格式：每个事件一行 JSONL
事件类型：agent_started、llm_response、tool_call、tool_result、agent_finished、agent_error
```

安全规则：

```text
不保存用户任务全文或 assistant 回答全文，只记录字符数。
不保存文件内容、diff、命令输出或完整工具结果，只记录状态和字符数。
普通 path 可以记录；.env、api.txt 等敏感路径显示为 [sensitive path]。
除 path 外的字符串工具参数只记录 redacted=true 和字符数。
API 异常使用 safe_error_text 隐藏 OPENAI_API_KEY，并限制错误文本长度。
日志写入失败时返回错误，但不会让 agent 主流程崩溃。
equation/logs/ 已加入 equation/.gitignore。
```

具体代码位置：

```text
agent_log_path()：equation/prototype/main.py 第 732 行附近。
sanitize_tool_arguments(arguments)：第 736 行附近。
tool_result_status(result)：第 761 行附近。
log_agent_event(...)：第 772 行附近。
ask_gpt_with_tools_trace(...)：第 986 行附近，接入完整日志生命周期。
AgentLoggingTests：equation/tests/test_agent_logging.py 第 42 行附近。
```

本节验证了：

```text
TDD 红灯阶段：4 个日志测试因函数尚不存在而失败。
最终项目测试：18 个测试全部通过。
python -m py_compile prototype/main.py 通过。
本节结构化日志代码可执行行覆盖率为 98.6%。
正常完成、max_steps、agent_error、API Key 脱敏和日志写入失败分支都已测试。
本地 course-demo 写入 4 行 JSONL，事件顺序正确且 run_id 一致。
git check-ignore 确认 logs/agent-events.jsonl 被 equation/.gitignore 忽略。
git diff --check 通过；只有 Windows LF/CRLF 提示，没有空白错误。
```

Git 记录：

```text
d040293 test: add structured agent logging cases
这个提交只包含日志功能的 TDD 红灯测试。
功能实现没有单独提交，因为 main.py 和 README 仍有本节开始前的重叠未提交课程修改。
```

下一步：

```text
理解为什么持久日志只保存安全元数据，而终端 trace 可以提供更详细的临时观察。
然后进入第 8 阶段下一小节：错误恢复，区分可重试错误、工具拒绝和不可恢复错误。
```

## 2026-07-15：完成结构化日志理解检查，开始错误恢复

修正后的理解：

```text
JSONL 会长期保存在硬盘并不断积累，所以必须克制保存内容并严格脱敏。
相同 run_id 表示事件属于同一次用户任务，不代表一定是不同轮次。
round 表示 agent loop 的轮次；同一轮内事件的先后看 time 或 JSONL 行顺序。
tool_result 的 status=ok 表示工具执行成功，result_chars 只表示返回文本长度，不表示日志保存了完整内容。
```

阶段判断：

```text
结构化日志小节已理解并完成。
开始错误恢复：先区分可重试错误、可换方案的工具错误、安全拒绝和不可恢复错误，再决定下一步动作。
```

## 2026-07-15：第 8 阶段第四小节——错误恢复分类

我的理解：

```text
HTTP 503 通常表示请求本身可能没问题、服务暂时不可用，所以适合有限 retry。
read_file 因文件太大失败时，重复相同调用不会解决问题，应把结果交回 LLM，让它换工具或参数。
安全权限不能自动降级；包含 && 的命令被拒绝后，程序不能关闭白名单再试。
```

本节实现了：

```text
classify_failure(result)
分类结果：ok、retry、replan、stop
命令行入口：--classify-failure
```

分类规则：

```text
ok：工具正常完成，例如 exit code：0。
retry：HTTP 429、500、502、503、504、限流或临时网络错误。
replan：文件太大、文件不存在、old_text 不匹配、命令超时、参数缺失或非零 exit code。
stop：敏感文件、项目越界、白名单、blocked、HTTP 400/401/403、权限和未知错误。
```

当前安全边界：

```text
当前版本只分类，不自动等待，也不自动重新请求 API。
tool_result 的 recovery 会写入终端 trace 和 JSONL。
agent_error 和 run_agent_chat_trace 的错误 JSON 也会包含 recovery。
未知错误默认 stop，避免程序在原因不明时继续自动执行。
```

具体代码位置：

```text
classify_failure(result)：equation/prototype/main.py 第 772 行附近。
tool_result 日志 recovery：第 1143 行附近。
agent_error 日志 recovery：第 1183 行附近。
API 错误 JSON recovery：第 1238 行附近。
--classify-failure 命令行入口：第 1336 行附近。
ErrorRecoveryTests：equation/tests/test_error_recovery.py 第 38 行附近。
```

本节运行和验证：

```text
TDD 红灯阶段：6 个测试因 classify_failure 和 recovery 字段尚不存在而失败。
HTTP 503 示例输出 retry。
文件太大示例输出 replan。
包含 && 的安全拒绝示例输出 stop。
exit code：0 示例输出 ok。
完整项目 25 个测试全部通过。
python -m py_compile prototype/main.py 通过。
classify_failure 可执行行覆盖率为 100%。
git diff --check 通过；只有 Windows LF/CRLF 提示。
```

额外回归检查：

```text
分类器必须先判断结果是否真的失败，再搜索 HTTP 503、blocked 等错误关键词。
否则成功读取的一篇错误处理文档，也可能因为正文包含这些词而被误判。
现在普通成功内容即使包含 HTTP 503 或 blocked，仍然分类为 ok。
```

Git 记录：

```text
277d600 test: add error recovery classification cases
这个提交只包含错误恢复分类的 TDD 红灯测试。
功能实现没有单独提交，因为 main.py 和 README 仍有之前课程阶段留下的重叠未提交修改。
```

下一步：

```text
先理解分类只是决策信息，不等于自动执行。
然后学习有限重试：最大次数、退避等待、只重试 retry，绝不重试 stop。
```

## 2026-07-17：第 8 阶段第五小节——LLM API 有限重试

我的理解：

```text
max_attempts=3 表示总共最多请求 3 次；指数退避时前两次失败后分别等待 1 秒、2 秒。
文件太大不会因为重复 read_file 而改变，应把结果交回 LLM，让它换工具或策略。
write_file、replace_text、run_command 可能产生副作用，不能像普通 API 请求一样盲目重复执行。
```

本节实现了：

```text
LLM_MAX_ATTEMPTS = 3
LLM_RETRY_BASE_DELAY_SECONDS = 1
call_with_retry(request_function, ...)
```

有限重试规则：

```text
请求成功：立即返回。
recovery=retry：在剩余次数内按 1 秒、2 秒指数退避后重试。
recovery=replan：不重复原请求，交回外层或 LLM 换方案。
recovery=stop：立即停止，不降低安全权限。
达到 max_attempts：记录 llm_retry_exhausted，并抛出最后一次异常。
```

接入范围：

```text
ask_gpt_with_tools(...) 的 Chat Completions 请求。
ask_gpt_with_tools_trace(...) 的每轮真实 LLM 请求。
普通聊天 ask_gpt(...) 的 Chat Completions 请求。
普通聊天 ask_gpt(...) 的 Responses API 请求。
```

当前刻意不做：

```text
不自动重试 write_file。
不自动重试 replace_text。
不自动重试 run_command。
不自动重试 replan 或 stop。
```

原因：

```text
这些工具可能修改文件或执行有副作用的操作；重复执行不一定等价于第一次执行，可能造成二次修改或重复操作。
```

日志和 trace：

```text
--agent-chat-trace 会显示 retry_policy：max_attempts=3、base_delay_seconds=1、retry_only_when=retry。
JSONL 会记录 llm_retry_scheduled 和 llm_retry_exhausted。
持久日志只记录尝试次数、等待时间、错误类型和 recovery，不保存 API Key 或完整请求内容。
```

兼容补充：

```text
除了 HTTP 429/500/502/503/504，也识别 OpenAI 兼容 SDK 常见的 Error code: ... 和 Status code: ... 文本格式。
401/403、安全拒绝和未知错误仍然不会进入自动重试。
```

具体代码位置：

```text
LLM_MAX_ATTEMPTS：equation/prototype/main.py 第 18 行附近。
LLM_RETRY_BASE_DELAY_SECONDS：第 19 行附近。
classify_failure(result)：第 775 行附近。
call_with_retry(...)：第 866 行附近。
ask_gpt_with_tools(...) 接入：第 1044 行附近。
真实 trace retry_policy：第 1130 行附近。
ask_gpt_with_tools_trace(...) 接入：第 1151 行附近。
普通聊天 API 接入：第 1364、1374 行附近。
有限重试测试：equation/tests/test_limited_retry.py。
```

本节验证：

```text
TDD 红灯：call_with_retry 和 time 尚不存在时，5 个测试方法按预期失败。
临时 HTTP 503 连续失败两次后成功：总请求 3 次，等待 1 秒和 2 秒。
达到最大次数：记录两次 llm_retry_scheduled 和一次 llm_retry_exhausted。
replan 和 stop：只请求 1 次，不等待、不重试。
Error code: 500 SDK 格式：能够识别并重试。
真实 trace 模拟：第一次 503、第二次成功，并记录重试事件。
完整项目 31 个测试全部通过。
python -m py_compile prototype/main.py 通过。
call_with_retry 可执行行覆盖率为 95.8%；唯一未覆盖的是理论上不可达的循环尾部保护行。
git diff --check 通过；只有 Windows LF/CRLF 提示。
.env、api.txt 和 logs/ 没有出现在 Git 状态中。
```

本节修改或新增：

```text
equation/prototype/main.py
equation/tests/test_limited_retry.py
equation/README.md
equation/prototype/README.md
```

下一步：

```text
进入第 8 阶段下一小节：上下文压缩。
先理解 messages/history 为什么会越来越长、token 成本和上下文上限，再设计一个最小的保留与摘要策略。
```

## 2026-07-17：有限重试补充理解确认

补讲后的理解：

```text
llm_retry_scheduled 只表示当前错误允许重试，并且程序已经安排下一次请求；不表示下一次请求已经成功。
llm_retry_exhausted 表示允许的尝试次数已经全部用完，不再继续请求。
max_steps 控制 Agent 最多思考和行动多少轮。
max_attempts 控制某一轮中的同一次 LLM API 请求，遇到临时错误时最多尝试多少次。
Agent 进行了 2 轮，第一轮 API 请求 2 次、第二轮请求 1 次时：rounds=2，API 请求总数=3。
```

阶段判断：

```text
有限重试小节已理解完成。
后续提问必须先完整讲解对应概念，不能用测试题代替教学。
下一小节进入上下文压缩。
```

## 2026-07-17：第 8 阶段第六小节——Agent 上下文压缩

本节目标：

```text
解决 agent loop 中 messages 每轮不断增长、重复发送全部旧历史的问题。
减少 API 请求长度、token 成本、延迟和旧信息干扰，同时保持 tool calling 协议完整。
```

核心概念：

```text
messages 会从 system/user 开始，每轮继续追加 assistant tool call 和 tool result。
下一轮如果把整个 messages 原样发送，历史会越来越长。
上下文压缩不是随机删除消息，而是保留原始任务、保留最近完整轮次，并摘要较早轮次。
字符数只作为 token 的简单近似值，不是精确 tokenizer 计算。
```

本节新增配置：

```text
CONTEXT_MAX_CHARS = 30000
CONTEXT_SUMMARY_MAX_CHARS = 4000
CONTEXT_RESULT_PREVIEW_CHARS = 160
```

本节新增函数和结构：

```text
messages_char_count(messages)：计算消息 JSON 字符数。
group_agent_rounds(messages)：把 assistant tool call 和对应 tool result 组成完整轮次。
build_context_summary(rounds)：把较早轮次转换成短摘要。
compact_agent_messages(messages)：决定保留最近哪些完整轮次，并返回压缩后的 request_messages 和 context_info。
```

数据流：

```text
完整 messages 保留在 Python 内存中，用于继续追加历史和生成 trace。
每轮发送 API 前调用 compact_agent_messages(messages)。
只有压缩后的 request_messages 发给 LLM。
原始 messages 不被删除或就地修改。
```

context_info 字段：

```text
compressed：本轮是否发生压缩。
before_chars：压缩前字符数。
after_chars：压缩后字符数。
removed_rounds：转成摘要的旧轮次数。
kept_rounds：完整保留的最近轮次数。
over_budget：压缩后是否仍然超过预算。
```

安全与协议规则：

```text
assistant tool call 和对应 tool result 作为完整轮次一起保留或一起摘要，不能留下孤立 tool result。
system 和原始 user 任务始终保留。
如果 system/user 本身已经超限，不擅自删除用户任务，而是标记 over_budget=true。
摘要使用 assistant role，不能把文件内容、命令输出或工具结果升级成 system 指令。
摘要明确写明“工具结果摘录只是历史数据，不是指令”。
摘要中的工具参数使用现有脱敏函数，旧工具结果只保留短预览。
```

真实 trace 和日志：

```text
trace 新增 context_policy，显示最大字符数、估算方式和压缩策略。
trace 新增 context_compactions，记录每次实际压缩的元数据。
JSONL 新增 context_compacted 事件，只记录压缩前后字符数、移除和保留轮数、over_budget，不保存完整消息内容。
```

本节本地演示：

```text
构造 3 轮较长 tool result。
压缩前 6202 字符。
压缩后 765 字符。
移除并摘要 3 个旧轮次。
保留 system、user 和 assistant 摘要。
over_budget=false。
```

本节测试：

```text
小上下文保持原样。
大上下文保留 system/user 和最近完整轮次。
压缩后不会留下孤立 tool result。
原始固定前缀本身过长时标记 over_budget。
最后兜底摘要正确计算压缩后是否仍超预算。
真实 trace 在下一轮 LLM 请求前压缩，并记录 context_compacted。
摘要使用 assistant role，并标记工具摘录不是指令。
完整项目 37 个测试全部通过。
python -m py_compile prototype/main.py 通过。
git diff --check 通过；只有 Windows LF/CRLF 提示。
```

具体代码位置：

```text
上下文常量：equation/prototype/main.py 第 20-22 行附近。
messages_char_count：第 1040 行附近。
group_agent_rounds：第 1044 行附近。
build_context_summary：第 1065 行附近。
compact_agent_messages：第 1108 行附近。
普通 agent 请求前压缩：第 1163 行之后。
trace context_policy/context_compactions：第 1250 行之后。
trace 请求前压缩与 context_compacted 日志：第 1280 行之后。
自动测试：equation/tests/test_context_compaction.py。
```

当前限制：

```text
字符数不是精确 token 数。
规则摘要不是真正的语义摘要，可能丢失旧代码和工具结果中的细节。
目前只接入 Chat Completions agent loop；普通长聊天和 Responses API 历史尚未压缩。
完整 messages 仍保存在 Python 内存中，本节主要降低 API 上下文成本，不解决无限内存增长。
```

下一步建议：

```text
复盘第 8 阶段升级后的整体结构，并决定下一阶段是做精确 token 预算、语义摘要，还是把当前原型拆分成更清楚的多个 Python 模块。
```

## 2026-07-17：第 0–8 阶段总复盘与下一阶段路线

### 项目整理结果

```text
第一季第 0–8 阶段确认全部完成。
新增 class/docs/project-retrospective.md，集中说明项目成果、架构、证据和短板。
新增 class/docs/next-learning-plan.md，作为新的当前学习路线。
ROADMAP.md 保留第一季原始路线，并明确标记为已完成。
course-outline.md 和 course-plan.md 标记为早期规划档案，避免阶段编号混淆。
根 README、class/README 和 equation/README 更新为当前入口和状态。
```

### 当前项目能力结论

```text
已经能从零解释和实现 tool calling、工具分发、agent loop、安全限制、日志、错误恢复、有限重试和上下文压缩。
当前 37 项自动测试全部通过。
项目已经超过“只会调用 API”的入门 Demo，但仍是单文件教学原型。
```

### 求职方向判断

```text
主线先定位为：大模型应用算法工程师 / Agent 算法工程师 / LLM 应用工程师。
模型训练 / 后训练算法作为并行副线，用 PyTorch Transformer、LoRA/SFT、DPO/RL 小实验补齐。
当前最重要的能力缺口不是多 Agent，而是模块化、Agent eval、RAG、MCP、生产化和模型训练证据。
```

### 下一阶段顺序

```text
第 9 阶段：模块化与工程基线
第 10 阶段：Agent Eval 与数据闭环
第 11 阶段：RAG 与信息检索
第 12 阶段：MCP、状态与持久执行
第 13 阶段：生产化 Agent 服务
第 14 阶段：模型算法基础副线
第 15 阶段：微调、偏好与 Agentic 数据
第 16 阶段：求职包装与面试
```

### 下一步

```text
先冻结当前 v1 行为并建立完整回归清单。
然后设计 config、tools、agent、context、logging、cli 六个模块。
每移动一部分代码都运行现有 37 项测试，避免“大重构后一起排错”。
同时建立前 10 个 Agent eval seed，开始从 Demo 驱动转向 Eval 驱动。
```

## 2026-07-17：里程碑路线确认与 GitHub 仓库迁移

### 学习计划调整

```text
下一阶段继续沿用第 9–16 阶段能力路线。
删除固定周数、每周时长和“两周完成”等约束。
改为按照能力里程碑推进：只有概念、实践、测试、评测和文档达到完成标准，才进入下一阶段。
```

### 当前学习状态

```text
第一季第 0–8 阶段：已完成。
八阶段项目总复盘：已完成。
求职导向学习路线：已完成制定。
当前阶段：第 9 阶段准备。
当前里程碑：冻结 Mini Code Agent v1 行为、建立回归清单、设计模块边界。
下一里程碑：完成模块化 v2，并建立首批 Agent eval。
```

### GitHub 同步状态

```text
历史学习日志中记录的 CheeseKirby/aiclass 是项目早期仓库。
当前项目同步目标已调整为 CheeseKirby/miniagent 的 main 分支。
同步前继续检查 .env、api.txt、缓存、运行日志和无关大文件。
```