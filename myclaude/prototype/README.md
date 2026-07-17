# prototype

这里放 mini code agent 的原型代码。

## 第 8 阶段：安全、日志、错误恢复和上下文压缩

当前文件：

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

如果你使用中转服务，再设置中转地址：

```powershell
$env:OPENAI_BASE_URL="https://你的中转地址/v1"
```

如果中转服务不支持 Responses API，可以切换到 Chat Completions 兼容模式：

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

说明：

```text
OPENAI_API_KEY 负责提供调用凭证。
OPENAI_BASE_URL 负责告诉 SDK 请求哪个接口地址。
OPENAI_MODEL 负责指定模型名称，要使用你的服务商支持的模型名。
OPENAI_API_STYLE 负责选择 API 调用方式，默认 responses，中转不支持时可用 chat。
.env 已经被 .gitignore 忽略，不要把 key 写进代码，也不要提交到 GitHub。
如果 PowerShell 里也设置了同名环境变量，PowerShell 里的值优先。
```

## 运行

```powershell
python prototype/main.py
```

输入：

```text
你好，请用一句话解释什么是 API
```

退出：

```text
exit
```

## 本地测试 read_file

第 2 阶段可以先不请求 GPT，直接测试读取文件工具。

在 `myclaude` 目录运行：

```powershell
python prototype\main.py --read-file README.md
```

这个命令会读取当前实践项目里的 `README.md`。

为了安全，`read_file` 只允许读取 `myclaude/` 项目内的 UTF-8 文本文件，并且不允许读取 `.env`、`api.txt` 这类敏感文件。

## 本地测试 write_file

第 5 阶段可以先不请求 GPT，直接测试写文件工具。

在 `myclaude` 目录运行：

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

为了安全，`write_file` 只能写入 `myclaude/` 项目目录里的文本文件，不能写入 `.env`、`api.txt` 这类敏感文件，已有文件写入前会创建 `.bak` 备份。

## 本地测试 replace_text

第 8 阶段可以先不请求 GPT，直接测试局部替换工具。

在 `myclaude` 目录运行：

```powershell
python prototype\main.py --replace-text prototype\examples\replace-text-demo.txt "等待局部修改" "局部修改完成"
python prototype\main.py --read-file prototype\examples\replace-text-demo.txt
python prototype\main.py --tool-call-file prototype\examples\tool-call-replace-text.json
```

相关代码和示例位置：

```text
prototype/main.py 里的 replace_text(path, old_text, new_text)：局部替换唯一匹配的文本。
prototype/main.py 里的 TOOL_SCHEMAS 和 dispatch_tool(...)：让 LLM 能选择并执行 replace_text。
prototype/examples/replace-text-demo.txt：练习用文本文件。
prototype/examples/tool-call-replace-text.json：真实 tool call 参数示例。
tests/test_replace_text.py：replace_text 的自动测试。
```

为了安全，`replace_text` 会限制项目路径、拒绝敏感文件、限制文件大小，并要求 `old_text` 恰好出现一次。成功修改前会创建 `.bak`，完成后会返回 diff。

## 本地测试 run_command

第 6 阶段可以先不请求 GPT，直接测试命令工具。

在 `myclaude` 目录运行：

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

为了安全，`run_command` 只允许少数命令，会在 `myclaude/` 项目目录里运行，并且有 10 秒 timeout，也不允许 `&&`、`||`、`;`、`|`、`>`、`<` 这类 shell 连接或重定向符号。

## 本地测试 mini agent

第 7 阶段可以先不请求 GPT，直接观察最小 agent loop。

在 `myclaude` 目录运行：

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

第 7 阶段如果要用真实 API 学，就使用 trace 入口。

在 `myclaude` 目录运行：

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

每次运行 `--agent-chat-trace`，程序都会生成一个新的 `run_id`，并把事件逐行追加到：

```text
logs/agent-events.jsonl
```

在 `myclaude` 目录查看最后 20 条：

```powershell
Get-Content logs\agent-events.jsonl | Select-Object -Last 20
```

相关代码位置：

```text
prototype/main.py 里的 sanitize_tool_arguments(arguments)：隐藏敏感工具参数。
prototype/main.py 里的 tool_result_status(result)：判断工具结果状态。
prototype/main.py 里的 log_agent_event(...)：追加一行 JSONL。
prototype/main.py 里的 ask_gpt_with_tools_trace(...)：记录 agent 生命周期事件。
tests/test_agent_logging.py：验证 JSONL、脱敏、max_steps 和 agent_error。
```

持久日志只保留排错需要的元数据，不保存任务全文、回答全文、文件内容、diff 或命令输出。`logs/` 已被 Git 忽略。

运行测试：

```powershell
python -m unittest tests.test_agent_logging -v
```

## 本地测试错误恢复分类

在 `myclaude` 目录运行：

```powershell
python prototype\main.py --classify-failure "错误：HTTP 503 Service Unavailable"
python prototype\main.py --classify-failure "错误：文件太大，当前限制是 20000 字节。"
python prototype\main.py --classify-failure "错误：命令里不允许使用 &&。"
python prototype\main.py --classify-failure "exit code：0"
```

输出依次应为 `retry`、`replan`、`stop`、`ok`。

相关代码位置：

```text
prototype/main.py 里的 classify_failure(result)：把结果分成 ok、retry、replan、stop。
prototype/main.py 里的 ask_gpt_with_tools_trace(...)：把 recovery 写进 tool result trace 和 JSONL。
prototype/main.py 里的 run_agent_chat_trace(...)：API 异常响应中包含 recovery。
tests/test_error_recovery.py：分类、trace、日志和命令行入口测试。
```

错误分类仍然保留。现在 LLM API 请求会在 `recovery=retry` 时进行有限重试；安全拒绝和未知错误仍使用 `stop`，不会自动降低权限。

## LLM API 有限重试

相关代码位置：

```text
prototype/main.py 里的 LLM_MAX_ATTEMPTS：默认总尝试次数为 3。
prototype/main.py 里的 LLM_RETRY_BASE_DELAY_SECONDS：基础等待时间为 1 秒。
prototype/main.py 里的 call_with_retry(...)：执行 1 秒、2 秒的指数退避。
prototype/main.py 里的 ask_gpt_with_tools_trace(...)：把重试包装在每轮 LLM API 请求外面。
tests/test_limited_retry.py：有限次数、退避等待、安全停止和日志测试。
```

当前范围：

```text
LLM API 临时错误：有限重试。
工具返回 replan：交回 LLM 换工具或参数。
安全或权限 stop：立即停止。
write_file、replace_text、run_command：不自动重试，避免重复副作用。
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

第 3 阶段可以继续不请求 GPT，直接测试找文件和搜文本。

在 `myclaude` 目录运行：

```powershell
python prototype\main.py --list-files
python prototype\main.py --search-text read_file
```

这两个命令分别表示：

```text
--list-files：列出 myclaude/ 项目里的文件。
--search-text：搜索关键词出现在哪些文件和行号。
```

程序会忽略 `.git`、`.venv`、`venv`、`__pycache__`、`node_modules`、`dist`、`build` 这些目录，也会跳过 `.env`、`api.txt` 这类敏感文件。

`search_text` 会逐行搜索文件，所以可以用来定位大文件里的关键词；为了避免输出太多，当前最多返回前 80 条结果。

## 本地测试工具分发

第 4 阶段先不依赖 GPT，模拟“模型请求工具，Python 执行工具”。

在 `myclaude` 目录运行：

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

优先理解成：

```text
请求已经到达某个服务端，但被中转服务、网关或服务商策略拦截。
```

排查顺序：

```text
1. 中转服务一般先设置 OPENAI_API_STYLE="chat"。
2. OPENAI_BASE_URL 要填写 API 地址，通常以 /v1 结尾。
3. OPENAI_MODEL 要填写中转服务支持的模型名。
4. 先输入“你好”这种简单内容测试。
5. 检查中转服务后台是否有余额、额度、模型权限或 IP 限制。
```

不要把真实 API key 发到聊天窗口。
