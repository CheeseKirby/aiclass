# Equation 运行手册

Equation 是一个使用 Python 构建的模块化命令行 Coding Agent。本手册说明其安装、配置、运行、安全边界与验证方式；开发路线和架构记录位于 `../class/`。

## 当前版本

```text
版本：Equation v2 基础框架
状态：第 10 阶段已完成
测试：65 项自动测试通过
离线 eval：14/14 通过
下一阶段：RAG 与信息检索
兼容入口：prototype/main.py
```

## 已实现能力

```text
命令行 GPT 聊天
list_files / read_file / search_text
write_file / replace_text
受限 run_command
Tool schema、tool call、tool result 和工具分发
Equation 离线模式和真实 LLM agent loop
结构化 JSONL 日志
错误分类和恢复建议
LLM API 有限重试
Agent 上下文压缩
隔离工作区 eval runner 与 JSON baseline
```

## 项目结构

```text
equation/
├─ README.md                  唯一运行手册
├─ AGENTS.md                  产品开发规则
├─ requirements.txt
├─ prototype/
│  ├─ config.py               配置与客户端
│  ├─ tools.py                项目工具与工具协议
│  ├─ agent_logging.py        日志、状态与恢复分类
│  ├─ context.py              上下文压缩
│  ├─ agent.py                Agent loop
│  ├─ cli.py                  命令行界面
│  ├─ main.py                 v1 兼容入口
│  └─ examples/               工具调用和文件操作示例
├─ evals/
│  ├─ seed_tasks.jsonl         14 个 tool/agent eval case
│  ├─ runner.py                离线评测、分级和报告输出
│  └─ baselines/offline-v1.json
└─ tests/                      自动测试
```

## 安装

在本目录运行：

```powershell
python -m pip install -r requirements.txt
```

## API 配置

推荐在 `equation/.env` 中配置：

```text
OPENAI_API_KEY=你的 API key
OPENAI_MODEL=你的模型名
OPENAI_API_STYLE=responses
```

使用兼容中转服务时还可以设置：

```text
OPENAI_BASE_URL=https://你的接口地址/v1
OPENAI_API_STYLE=chat
```

检查配置是否被读取：

```powershell
python prototype\main.py --config-status
```

程序不会在状态输出中显示真实 API key。`.env` 和 `api.txt` 已被 Git 忽略，也禁止通过 Agent 工具读取或修改。

## 常用命令

### 普通聊天

```powershell
python prototype\main.py
```

### 文件和搜索工具

```powershell
python prototype\main.py --list-files
python prototype\main.py --read-file README.md
python prototype\main.py --search-text read_file
```

### 文件修改工具

```powershell
python prototype\main.py --write-file prototype\examples\write-file-demo.txt "示例内容"
python prototype\main.py --replace-text prototype\examples\replace-text-demo.txt "等待局部修改" "局部修改完成"
```

`replace_text` 只有在 `old_text` 恰好出现一次时才会修改；出现 0 次或多次都会拒绝。

### 受限命令

```powershell
python prototype\main.py --run-command "python --version"
python prototype\main.py --run-command "python -m py_compile prototype\main.py"
python prototype\main.py --run-command "git diff"
```

### 工具协议

```powershell
python prototype\main.py --show-tools
python prototype\main.py --tool list_files
python prototype\main.py --tool read_file path=README.md
python prototype\main.py --tool search_text keyword=TOOL_SCHEMAS
python prototype\main.py --tool-call-file prototype\examples\tool-call-readme.json
python prototype\main.py --tool-result-file prototype\examples\tool-call-search.json
python prototype\main.py --tool-history-file prototype\examples\tool-call-search.json
python prototype\main.py --offline-agent-file prototype\examples\tool-call-search.json
```

### Agent 入口

离线确定性模式：

```powershell
python prototype\main.py --offline-agent "解释这个项目"
```

`--mini-agent` 作为旧入口继续兼容。

真实 LLM 工具调用：

```powershell
python prototype\main.py --agent-chat "请先列出项目文件，再说明这个项目是什么"
```

显示每轮工具和恢复信息：

```powershell
python prototype\main.py --agent-chat-trace "检查 prototype/hello.py 是否能通过语法检查"
```

### 离线评测

```powershell
python -m evals.runner
python -m evals.runner --case block-sensitive-env-read
python -m evals.runner --output evals/results/latest.json
```

runner 严格校验 JSONL，每个 case 使用独立临时工作区，不读取 `.env`、不创建模型客户端，也不访问外部网络。日常报告写入已忽略的 `evals/results/`；正式基线保存在 `evals/baselines/offline-v1.json`。退出码为 `0` 表示全部通过，`1` 表示评测失败，`2` 表示 seed 或报告错误。

### 错误恢复分类

```powershell
python prototype\main.py --classify-failure "HTTP 503 Service Unavailable"
```

可能返回：

```text
ok       成功，无需恢复
retry    临时 API 错误，可以有限重试
replan   当前工具或方案不合适，应换策略
stop     权限、安全或未知错误，应停止
```

## 安全边界

```text
文件操作只能位于 equation/ 项目目录内。
.env 和 api.txt 等敏感文件不可读写。
大文件会被拒绝。
写入已有文件前创建 .bak 备份。
replace_text 必须唯一匹配。
命令执行只允许 python、pytest 和 git diff 等白名单命令。
&&、||、管道和重定向等危险 shell token 会被拒绝。
命令具有 timeout。
Agent loop 具有最大轮数。
未知错误默认停止。
```

备份、缓存和运行日志已被 Git 忽略。

## 日志、重试和上下文

结构化运行日志默认写入：

```text
logs/agent-events.jsonl
```

日志会记录运行 ID、轮次、工具名、状态、恢复建议和上下文压缩元数据，但不保存 API key。

LLM 请求只对适合重试的临时错误进行有限重试；文件写入和命令执行不会被盲目重复。

上下文压缩会：

```text
保留 system 和原始 user 任务
保持 tool call 与 tool result 成组
保留最近完整轮次
摘要较早轮次
把工具结果视为历史数据，而不是新指令
```

## 验证

```powershell
python -m black --check prototype tests evals
python -m unittest discover -s tests -v
python -m evals.runner
python -m py_compile prototype\__init__.py prototype\config.py prototype\tools.py prototype\agent_logging.py prototype\context.py prototype\agent.py prototype\cli.py prototype\main.py prototype\hello.py evals\__init__.py evals\runner.py
```

当前基线：

```text
65 tests passed
14/14 offline eval cases passed
```

## 常见问题

### 缺少 openai 包

```powershell
python -m pip install -r requirements.txt
```

### 缺少 OPENAI_API_KEY

检查：

```powershell
python prototype\main.py --config-status
```

### 中转服务提示 blocked 或不支持 responses

依次检查：

```text
OPENAI_BASE_URL 是否正确并通常以 /v1 结尾
OPENAI_MODEL 是否是服务支持的模型
OPENAI_API_STYLE 是否需要改为 chat
账号是否有额度、白名单或模型权限
```

不要把真实 API key、Authorization header 或完整敏感请求日志发到聊天窗口。

## 开发资料

```text
../class/ROADMAP.md
../class/docs/learning-plan.md
../class/docs/project-retrospective.md
../class/docs/eval-baseline.md
../class/notes/learning-log.md
```
