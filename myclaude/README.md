# myclaude 实践项目

这里放学习实践代码，也就是课程里逐步实现的 mini Claude / mini Codex 原型。

课程文档放在：

```text
../class/
```

## 当前阶段

第 0–8 阶段已经完成（2026-07-17）。当前版本作为 `v1` 教学原型冻结，下一阶段将先做模块化和 Agent eval。

```text
已完成：安全、日志、测试、错误恢复、有限重试和上下文压缩
当前里程碑：冻结 v1、建立回归清单、设计模块边界
后续路线：模块化 -> Agent eval -> RAG -> MCP -> 生产化
```

当前代码：

```text
prototype/main.py
```

它现在有这些能力：

```text
1. 命令行聊天：用户输入一句话 -> 程序调用 API -> 打印 GPT 回答。
2. 本地读文件：读取 myclaude/ 项目目录里的文本文件。
3. 列出文件：查看 myclaude/ 项目里有哪些文件。
4. 搜索文本：查找关键词出现在哪些文件和行号。
5. 离线工具分发：根据工具名和参数执行对应工具。
6. 工具说明书：用 tool schema 描述 GPT 可以请求哪些工具。
7. tool call 文件模拟：从 JSON 文件读取工具调用请求并执行。
8. tool result 文件模拟：把工具调用和执行结果包装成结构化结果。
9. tool history 文件模拟：把用户问题、tool call 和 tool result 放进对话历史。
10. 离线 agent loop 模拟：用 Python 模板模拟看到 tool result 后的最终回答。
11. Chat Completions 工具调用入口：让 LLM 根据工具说明书选择工具。
12. 本地写文件：写入 myclaude/ 项目目录里的文本文件，已有文件会先备份。
13. 受限运行命令：运行安全范围内的 python、pytest、git diff，并返回 stdout、stderr、exit code。
14. 离线 mini agent：不用真实 API，也能演示“任务 -> 选择工具 -> 执行工具 -> 观察结果 -> 继续 -> 总结”。
15. 真实 API agent trace：让 LLM 自己选择工具，并打印每一轮 tool call 和 tool result。
16. 第 8 阶段升级：最小 patch、结构化日志、错误分类、有限重试和上下文压缩。
```

现在还没有：

```text
生产级 token 精确计数、语义摘要和跨任务长期记忆
```

## 项目健康状态

```text
测试：37 passed
入口：prototype/main.py
实现形态：单文件教学原型
敏感配置：.env 和 api.txt 已被 Git 忽略
运行缓存：__pycache__、logs、.bak 已被 Git 忽略
```

课程复盘和下一阶段路线：

```text
../class/docs/project-retrospective.md
../class/docs/next-learning-plan.md
```

## 如何学习

先看当前复盘和路线：

```text
../class/docs/project-retrospective.md
../class/docs/next-learning-plan.md
../class/notes/learning-log.md（最后一条）
```

再到本目录运行代码。

## 安装依赖

在 `myclaude` 目录运行：

```powershell
python -m pip install -r requirements.txt
```

如果你的电脑没有 `python` 命令，可以先安装 Python，或者在 Codex 环境里使用它提示的 Python 路径。

## 设置 API key

临时设置方式只对当前 PowerShell 窗口有效：

```powershell
$env:OPENAI_API_KEY="你的 API key 或中转 key"
```

可选：指定模型。

```powershell
$env:OPENAI_MODEL="gpt-5.5"
```

如果你使用的是中转服务，还需要设置中转服务提供的接口地址：

```powershell
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
```

如果你的中转服务不支持 Responses API，可以切换到 Chat Completions 兼容模式：

```powershell
$env:OPENAI_API_STYLE="chat"
```

如果希望关闭终端后仍然生效，在 `myclaude` 目录创建 `.env` 文件：

```text
OPENAI_API_KEY=你的 API key 或中转 key
OPENAI_BASE_URL=https://你的中转地址/v1
OPENAI_MODEL=你的中转模型名
OPENAI_API_STYLE=chat
```

程序启动时会自动读取：

```text
myclaude/.env
```

可以用这个命令检查是否读到了配置，输出不会显示真实 key：

```powershell
python prototype\main.py --config-status
```

注意：

```text
OPENAI_API_KEY 可以放官方 key，也可以放中转服务给你的 key。
OPENAI_BASE_URL 只在使用中转服务时需要设置。
OPENAI_MODEL 要填写你的官方账号或中转服务支持的模型名。
OPENAI_API_STYLE 默认是 responses；中转服务报 /v1/responses 不支持时，改成 chat。
.env 已经被 .gitignore 忽略，不要把 key 写进代码，也不要提交到 GitHub。
如果 PowerShell 里也设置了同名环境变量，PowerShell 里的值优先。
```

## 运行

在 `myclaude` 目录运行：

```powershell
python prototype/main.py
```

输入示例：

```text
你好，请用一句话解释什么是 API
```

退出：

```text
exit
```

## 本地测试 read_file

第 2 阶段可以先不请求 GPT，直接测试读取文件工具：

```powershell
python prototype\main.py --read-file README.md
```

这个命令会读取当前实践项目里的 `README.md`。

为了安全，`read_file` 有这些限制：

```text
只能读取 myclaude/ 项目目录里的文件。
不能读取 .env、api.txt 这类敏感文件。
不能读取太大的文件。
当前只支持 UTF-8 文本文件。
```

## 本地测试 write_file

第 5 阶段可以先不请求 GPT，直接测试写文件工具：

```powershell
python prototype\main.py --write-file prototype\examples\write-file-demo.txt "你好，write_file"
python prototype\main.py --read-file prototype\examples\write-file-demo.txt
python prototype\main.py --tool-call-file prototype\examples\tool-call-write-demo.json
```

这些命令对应的代码位置：

```text
prototype/main.py 里的 write_file(path, content)：写入 UTF-8 文本文件。
prototype/main.py 里的 TOOL_SCHEMAS：包含 write_file 的工具说明书。
prototype/main.py 里的 dispatch_tool(tool_name, arguments)：把 write_file 工具名分发到 write_file(path, content)。
```

为了安全，`write_file` 有这些限制：

```text
只能写入 myclaude/ 项目目录里的文件。
不能写入 .env、api.txt 这类敏感文件。
已有文件写入前会创建 .bak 备份。
当前只支持 UTF-8 文本文件。
```

## 本地测试 replace_text

第 8 阶段用 `replace_text` 演示局部修改，避免重新覆盖整个文件：

```powershell
python prototype\main.py --replace-text prototype\examples\replace-text-demo.txt "等待局部修改" "局部修改完成"
python prototype\main.py --read-file prototype\examples\replace-text-demo.txt
python prototype\main.py --tool-call-file prototype\examples\tool-call-replace-text.json
```

第一次替换会成功并创建 `.bak` 备份。再次执行同一替换会因为找不到 `old_text` 而拒绝修改。

这些命令对应的代码位置：

```text
prototype/main.py 里的 replace_text(path, old_text, new_text)：只替换唯一匹配的文本。
prototype/main.py 里的 TOOL_SCHEMAS：包含 replace_text 的工具说明书。
prototype/main.py 里的 dispatch_tool(tool_name, arguments)：把工具参数分发给 replace_text。
tests/test_replace_text.py：验证成功替换、匹配失败、敏感文件和越界路径等情况。
```

`replace_text` 只有在 `old_text` 恰好出现一次时才会修改文件；出现 0 次或多次都会保持原文件不变。

## 本地测试 run_command

第 6 阶段可以先不请求 GPT，直接测试命令工具：

```powershell
python prototype\main.py --run-command "python --version"
python prototype\main.py --run-command "python -m py_compile prototype\main.py"
python prototype\main.py --run-command "git diff -- README.md"
python prototype\main.py --tool-call-file prototype\examples\tool-call-run-command.json
```

这些命令对应的代码位置：

```text
prototype/main.py 里的 run_command(command)：运行受限命令并返回 stdout、stderr、exit code。
prototype/main.py 里的 split_command(command)：把命令字符串拆成参数列表。
prototype/main.py 里的 is_allowed_command(parts)：检查命令是否在白名单内。
prototype/main.py 里的 TOOL_SCHEMAS：包含 run_command 的工具说明书。
prototype/main.py 里的 dispatch_tool(tool_name, arguments)：把 run_command 工具名分发到 run_command(command)。
```

为了安全，`run_command` 有这些限制：

```text
命令在 myclaude/ 项目目录里运行。
当前只允许 python、pytest、git diff 这几类命令。
python 只允许 --version、-m py_compile 或运行 prototype/ 下的脚本。
不允许 &&、||、;、|、>、< 这类 shell 连接或重定向符号。
命令有 10 秒 timeout。
返回 stdout、stderr 和 exit code。
```

## 本地测试 mini agent

第 7 阶段可以先不请求 GPT，直接观察最小 agent loop：

```powershell
python prototype\main.py --mini-agent "解释这个项目"
python prototype\main.py --mini-agent "检查这个项目语法是否正常"
python prototype\main.py --mini-agent "创建一个 demo 文件"
```

这些命令对应的代码位置：

```text
prototype/main.py 里的 choose_mini_agent_tool_calls(task)：根据任务选择要调用哪些工具。
prototype/main.py 里的 describe_tool_call(tool_call)：解释这一轮为什么调用这个工具。
prototype/main.py 里的 run_mini_agent(task)：按顺序执行 tool call，收集观察结果，并生成最终总结。
prototype/main.py 里的 main()：识别 --mini-agent 命令。
```

注意：

```text
这个 --mini-agent 是离线规则版，用来学习 agent loop 的结构。
它不是真 GPT，不会真的理解所有任务。
真实版本仍然是 --agent-chat，但需要中转 API 支持 Chat Completions tools。
```

## 真实 API 学习 agent loop

第 7 阶段如果要用真实 API 学，就使用 trace 入口：

```powershell
$env:OPENAI_API_KEY="你的中转 key"
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
$env:OPENAI_MODEL="你的中转模型名"
$env:OPENAI_API_STYLE="chat"

python prototype\main.py --agent-chat-trace "请解释这个项目，必要时先读取 README.md"
python prototype\main.py --agent-chat-trace "请检查这个项目语法是否正常"
```

这些命令对应的代码位置：

```text
prototype/main.py 里的 to_chat_tools()：把 TOOL_SCHEMAS 转成 Chat Completions tools 格式。
prototype/main.py 里的 ask_gpt_with_tools_trace(client, model, user_text)：真实请求 LLM，并记录每一轮 tool call 和 tool result。
prototype/main.py 里的 run_agent_chat_trace(user_text)：读取环境变量、创建 API client，并运行 trace。
prototype/main.py 里的 main()：识别 --agent-chat-trace 命令。
```

看输出时重点看：

```text
tools_sent_to_llm：Python 发给 LLM 的工具说明书列表。
max_steps：本次最多允许 LLM 连续调用工具的轮数，当前默认是 10。
rounds：真实 LLM 的多轮工具调用过程。
tool_calls：LLM 这轮选择了哪个工具、填了什么参数。
result_preview：Python 执行工具后的结果预览。
final_answer：LLM 看到工具结果后生成的最终回答。
```

注意：

```text
不要把 API key 写进代码或提交到 GitHub。
如果输出里出现 blocked，说明请求可能到达了中转服务，但被服务商或网关策略拦截。
如果中转服务不支持 Chat Completions tools，--agent-chat-trace 也会失败。
如果 final_answer 显示达到最大工具调用轮数，说明 LLM 还在继续行动，程序先停下来避免无限循环。
如果 result_preview 显示文件太大，说明 read_file 的安全限制生效了，后续应改用 search_text 或 run_command。
```

## 查看结构化 agent 日志

运行 `--agent-chat-trace` 后，程序会把每个事件追加到：

```text
logs/agent-events.jsonl
```

查看最后 20 条事件：

```powershell
Get-Content logs\agent-events.jsonl | Select-Object -Last 20
```

日志中的主要事件：

```text
agent_started：一次用户任务开始。
llm_response：LLM 返回一轮响应。
tool_call：LLM 请求调用工具。
tool_result：Python 执行工具并得到结果。
agent_finished：正常完成或达到 max_steps。
agent_error：LLM/API 调用抛出异常。
```

所有事件用同一个 `run_id` 关联；`round` 表示 agent loop 的轮次。持久日志不会保存用户任务全文、assistant 回答全文、文件内容、diff 或命令输出。普通 `path` 可以记录，其他字符串工具参数只记录字符数；工具结果只记录 `status` 和 `result_chars`。

日志功能的自动测试：

```powershell
python -m unittest tests.test_agent_logging -v
```

`logs/` 已加入 `myclaude/.gitignore`，不要把运行日志提交到 GitHub。

## 本地测试错误恢复分类

第 8 阶段用 `classify_failure(result)` 判断错误之后应该重试、换方案还是停止：

```powershell
python prototype\main.py --classify-failure "错误：HTTP 503 Service Unavailable"
python prototype\main.py --classify-failure "错误：文件太大，当前限制是 20000 字节。"
python prototype\main.py --classify-failure "错误：命令里不允许使用 &&。"
python prototype\main.py --classify-failure "exit code：0"
```

预期依次输出：

```text
retry
replan
stop
ok
```

分类含义：

```text
ok：工具正常完成。
retry：临时 API 或网络错误，未来可以加入有限重试。
replan：重复原操作没有意义，应把结果交回 LLM，让它换工具或参数。
stop：安全、权限、配置或未知错误，停止自动处理并报告。
```

错误分类会继续把 `recovery` 写进 trace 和 JSONL。现在 LLM API 请求已经支持有限重试，但 `replan`、`stop` 和工具调用不会自动重复执行。

自动测试：

```powershell
python -m unittest tests.test_error_recovery -v
```

## LLM API 有限重试

真实聊天和 agent API 请求现在统一经过：

```python
call_with_retry(request_function)
```

默认策略：

```text
最多尝试 3 次，包括第一次正常请求。
第一次失败后等待 1 秒。
第二次失败后等待 2 秒。
第三次仍失败时停止并抛出最后一次异常。
只有 classify_failure(...) 返回 retry 才会重试。
replan 和 stop 会立即交回外层处理。
```

`--agent-chat-trace` 会显示：

```json
"retry_policy": {
  "max_attempts": 3,
  "base_delay_seconds": 1,
  "retry_only_when": "retry"
}
```

持久 JSONL 会记录：

```text
llm_retry_scheduled：准备等待后进行下一次 API 请求。
llm_retry_exhausted：达到最大尝试次数，停止重试。
```

第一版只自动重试 LLM API 请求，不自动重试 `write_file`、`replace_text`、`run_command` 等工具，避免重复修改文件或重复执行有副作用的命令。

相关代码和测试：

```text
prototype/main.py 里的 LLM_MAX_ATTEMPTS 和 LLM_RETRY_BASE_DELAY_SECONDS。
prototype/main.py 里的 call_with_retry(...)。
prototype/main.py 里的 ask_gpt_with_tools_trace(...)。
tests/test_limited_retry.py。
```

运行测试：

```powershell
python -m unittest tests.test_limited_retry -v
```

## Agent 上下文压缩

真实 agent 每轮都会把 `messages` 发给 LLM。随着 tool call 和 tool result 不断追加，请求会越来越长。当前版本在发送前调用：

```python
request_messages, context_info = compact_agent_messages(messages)
```

结构分工：

```text
messages_char_count(messages)：用 JSON 字符数估算上下文大小。
group_agent_rounds(messages)：把 assistant tool call 和后续 tool result 组成不可拆分的完整轮次。
build_context_summary(rounds)：把较早轮次压缩成短摘要。
compact_agent_messages(messages)：保留 system/user 和最近完整轮次，摘要更早轮次。
```

默认策略：

```text
上下文预算：30000 个 JSON 字符，作为 token 的简单近似值。
摘要最多：4000 个字符。
单个旧工具结果在摘要中最多保留 160 个字符预览。
原始 messages 不修改；只有发给 LLM 的 request_messages 被压缩。
```

压缩结果会返回：

```json
{
  "compressed": true,
  "before_chars": 6202,
  "after_chars": 765,
  "removed_rounds": 3,
  "kept_rounds": 0,
  "over_budget": false
}
```

安全规则：

```text
assistant tool call 和对应 tool result 按完整轮次保留或一起摘要，不能留下孤立 tool result。
压缩摘要使用 assistant role，不能把文件或命令输出升级成 system 指令。
摘要明确标注工具结果摘录只是历史数据，不是指令。
system 和原始 user 任务始终保留；如果它们本身超限，标记 over_budget，不擅自删除用户任务。
```

真实 trace 会显示 `context_policy` 和 `context_compactions`。发生压缩时，JSONL 会记录 `context_compacted`，只保存压缩前后字符数和轮次数，不保存完整消息内容。

当前限制：

```text
字符数只是 token 的近似值，不是模型 tokenizer 的精确计算。
摘要是规则模板，不是 LLM 生成的语义摘要，可能丢失旧代码中的细节。
当前先接入 Chat Completions agent loop，普通长聊天和 Responses API 历史尚未压缩。
```

自动测试：

```powershell
python -m unittest tests.test_context_compaction -v
```
## 本地测试 list_files 和 search_text

第 3 阶段可以继续不请求 GPT，直接测试找文件和搜文本：

```powershell
python prototype\main.py --list-files
python prototype\main.py --search-text read_file
```

这两个命令分别表示：

```text
--list-files：列出 myclaude/ 项目里的文件。
--search-text：搜索关键词出现在哪些文件和行号。
```

为了避免无关内容干扰，程序会忽略这些目录：

```text
.git
.venv
venv
__pycache__
node_modules
dist
build
```

`search_text` 会逐行搜索文件，所以可以用来定位大文件里的关键词；为了避免输出太多，当前最多返回前 80 条结果。
程序也会跳过 `.env`、`api.txt` 这类敏感文件。

## 本地测试工具分发

第 4 阶段先不依赖 GPT，模拟“模型请求工具，Python 执行工具”：

```powershell
python prototype\main.py --show-tools
python prototype\main.py --tool list_files
python prototype\main.py --tool read_file path=README.md
python prototype\main.py --tool search_text keyword=read_file
python prototype\main.py --tool-call-file prototype\examples\tool-call-readme.json
python prototype\main.py --tool-call-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-result-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-history-file prototype\examples\tool-call-search.json
python prototype\main.py --offline-agent-file prototype\examples\tool-call-search.json
python prototype\main.py --agent-chat "请先列出项目文件，再说明这个项目是什么"
```

这些命令对应的代码位置：

```text
prototype/main.py 里的 TOOL_SCHEMAS：给 GPT 看的工具说明书。
prototype/main.py 里的 show_tool_schemas()：把工具说明书打印出来。
prototype/main.py 里的 parse_tool_arguments(items)：解析 key=value 参数。
prototype/main.py 里的 dispatch_tool(tool_name, arguments)：根据工具名选择要执行的函数。
prototype/main.py 里的 run_tool_call(tool_call)：执行一个 JSON 形式的 tool call。
prototype/main.py 里的 build_tool_result(tool_call)：把 tool call 和执行结果包装成 tool result。
prototype/main.py 里的 build_tool_history(tool_call)：把用户问题、tool call 和 tool result 放进对话历史。
prototype/main.py 里的 build_offline_final_answer(tool_result)：用 Python 模板模拟最终回答。
prototype/main.py 里的 build_offline_agent_history(tool_call)：把 final answer 也放进 history。
prototype/main.py 里的 to_chat_tools()：把 TOOL_SCHEMAS 转成 Chat Completions tools 格式。
prototype/main.py 里的 ask_gpt_with_tools(client, model, user_text)：真实请求 LLM，让模型选择工具并处理 tool result。
prototype/main.py 里的 run_agent_chat(user_text)：运行 Chat Completions 工具调用入口。
prototype/main.py 里的 run_tool_call_file(path)：从文件读取 tool call JSON 并执行。
prototype/main.py 里的 run_tool_result_file(path)：从文件读取 tool call JSON，并输出结构化 tool result。
prototype/main.py 里的 run_tool_history_file(path)：从文件读取 tool call JSON，并输出离线对话历史。
prototype/main.py 里的 run_offline_agent_file(path)：输出离线 agent loop 示例。
prototype/main.py 里的 main()：识别 --tool 命令并调用 dispatch_tool。
```

示例文件位置：

```text
prototype/examples/tool-call-readme.json
prototype/examples/tool-call-search.json
prototype/examples/tool-call-write-demo.json
prototype/examples/tool-call-run-command.json
```

可以把它理解成：

```text
TOOL_SCHEMAS 告诉 GPT 有哪些工具、工具需要什么参数。
GPT 以后会发来类似 tool-call-readme.json 这样的 tool call。
Python 执行工具后，要把 tool result 再发回 GPT。
tool history 展示的是“GPT 下一轮能看到什么上下文”。
offline agent 是用 Python 模板模拟最终回答，不是真 GPT 生成。
--agent-chat 会真正请求兼容 Chat Completions tools 的 LLM。
现在我们先用命令行手动模拟工具调用、工具分发、工具结果、对话历史和最终回答；等 API 可用时，再用 --agent-chat 测试真实工具调用。
```

## 常见错误

如果看到：

```text
调用 GPT 失败：Your request was blocked.
```

说明：

```text
程序已经把请求发出去了，但请求被中转服务、网关或服务商策略拦截。
这通常不是 Python 语法错误，也不是 requirements.txt 的问题。
```

优先检查：

```text
1. OPENAI_API_STYLE 是否设置成中转服务支持的模式。多数中转服务先试 chat。
2. OPENAI_BASE_URL 是否是 API 地址，通常以 /v1 结尾。
3. OPENAI_MODEL 是否是中转服务支持的模型名。
4. 中转服务账号是否有余额、额度、白名单或可用模型权限。
5. 先用非常简单的输入测试，例如：你好。
```

不要把真实 API key、Authorization header 或完整敏感请求日志发到聊天窗口。
