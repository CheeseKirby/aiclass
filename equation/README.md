# Equation 运行手册

Equation 是一个使用 Python 构建的模块化命令行 Coding Agent。本手册说明其安装、配置、运行、安全边界与验证方式；开发路线和架构记录位于 `../class/`。

## 当前版本

```text
版本：Equation 0.3.0（第 13 阶段受控首版）
状态：第 11–13 阶段首版完成；保留明确的执行和部署边界
测试：217 项；本机 216 通过、1 项链接权限相关跳过（2026-09-07）
离线 eval：14/14 通过
当前成果：推理、分层记忆、安全恢复、项目检索、MCP stdio、本地鉴权服务和可安装交付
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
独立任务副本、持久预算和副作用意图日志
任务/项目/用户记忆与来源失效、删除
有来源版本和行号的实时项目检索
经宿主授权的外部只读 MCP 工具
安装入口 equation、离线诊断与本地鉴权任务服务
```

## 项目结构

```text
equation/
├─ README.md                  唯一运行手册
├─ AGENTS.md                  产品开发规则
├─ pyproject.toml              安装元数据与 equation 入口
├─ requirements.txt            旧入口在线依赖
├─ prototype/
│  ├─ config.py               配置、推理档位与客户端
│  ├─ inference.py            运行预算与最小模型适配
│  ├─ memory.py               SQLite 记忆、任务状态与项目检索
│  ├─ runtime.py              任务副本、授权、动作日志与恢复
│  ├─ mcp.py                  经宿主批准的 MCP stdio 客户端
│  ├─ service.py              本地鉴权任务服务
│  ├─ app.py                  可安装的宿主命令行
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

## 安装与新入口

要求 Python 3.11 或更高版本。在本目录安装；核心没有第三方运行依赖，在线模型是可选依赖：

```powershell
python -m pip install .
equation doctor
# 需要真实模型时再安装：
python -m pip install ".[online]"
```

已经提供本机验收的 wheel 时，可完全离线安装核心：

```powershell
python -m pip install --no-index --no-deps .\dist\equation_agent-0.3.0-py3-none-any.whl
```

`doctor` 不联网、不创建状态目录、不读取 `.env`，只显示配置是否存在，不显示密钥或 API 地址。未安装包时也可以在产品目录使用 `python -m prototype.app` 代替 `equation`。`prototype/main.py` 保持旧版兼容；新任务流程统一走 `equation`，避免在安装目录直接使用旧入口的默认文件根。

### 创建、执行和交付任务

```powershell
# 仅创建安全副本，不调用模型；--write 只授权修改副本
equation --state D:\EquationState create D:\MyProject "修复目标问题" --write --constraint "保持公开接口兼容"
equation --state D:\EquationState status <任务ID>

# 新入口只读取进程环境变量，不自动加载项目中的 .env
$env:OPENAI_API_KEY="自行配置的密钥"
$env:OPENAI_MODEL="明确选定的模型"
$env:OPENAI_API_STYLE="chat"
# 兼容服务需要时另设 OPENAI_BASE_URL；档位不代表服务端支持特定推理参数
equation --state D:\EquationState resume <任务ID>
equation --state D:\EquationState delivery <任务ID>
```

`run <源目录> <目标>` 合并创建和执行；支持 `--profile fast|balanced|deep`、`--constraint`、`--write`。默认为只读，模型即使自行构造写入请求也会被拒绝。

- **任务副本**：源项目和宿主状态目录必须互不包含。仅复制安全的、单文件不超过 20,000 字节的 UTF-8 文件；保留原始字节。敏感/忽略目录、链接和备份按策略排除，其他不可读取文件列入 `snapshot_omissions`；最多扫描 2,000 个候选文件、复制 10 MB，超限拒绝。它不是完整 Git clone，也不会自动安装项目依赖。
- **交付**：`delivery` 返回独立工作区、变更路径、前后字节版本、增加/修改/移除状态、副本遗漏说明和当前验收有效性。源项目不会被自动覆盖，需检查副本后自行应用改动。失败或中断时也可查看已经产生的改动。
- **验收**：普通 CLI 没有自动信任项目测试，因此模型结束仍是 `unverified`。可信宿主可通过 `TaskRuntime.run(..., verification_plan=VerificationPlan(...))` 提供可写范围外的验收器；只有检查通过才记录 `verified`。之后文件变化，查询会显示 `stale_verification`，而不是沿用旧成功结论。`verifications` 是历史证据，不代表任意后续版本。
- **隔离边界**：副本、状态库和基线相互分离，但不是 OS 沙箱。同一操作系统账户仍能读写自己的宿主目录；请用操作系统权限保护状态、凭据和可信验收器。仍不开放项目脚本、pytest、Git 或任意 shell。

### 分层记忆与项目检索

| 层级 | 实际行为 |
|---|---|
| 工作记忆 | 当前模型消息和有界摘要；首个 system/user 中的目标、约束保留，超预算停止而不是丢弃约束 |
| 任务记忆 | SQLite 持久化目标、约束、动作证据、预算和简短结果；不保存原始工具参数或整段聊天 |
| 项目记忆 | 按源项目标识分组，可附文件版本；宿主批准后供同项目任务检索 |
| 用户记忆 | 按宿主身份分组的明确偏好，不混入其他身份；不能引用项目文件 |

```powershell
equation --state D:\EquationState memory propose <任务ID> "保持公开接口兼容" --scope project --source main.py --ttl 86400
equation --state D:\EquationState memory approve <任务ID> <候选ID>
equation --state D:\EquationState memory recall <任务ID> "接口"
equation --state D:\EquationState memory forget <任务ID> <记忆ID>
```

候选内容不会自动成为记忆；模型只可调用 `recall_memory`，不能批准、修改持久约束或给自己授权。有来源的记忆在文件变化、删除或到期后失效；无来源记忆仅代表宿主确认的说法，不是自动核实的事实。正文有长度和疑似凭据检查，但不是完整秘密检测器；删除是数据库记录删除，不承诺擦除宿主备份或存储介质。

`retrieve_project(query)` 已接入模型工具列表，按文件路径和文本行做实时关键词检索，返回路径、行号、摘录和原始字节 SHA-256。默认最多 8 个结果，最多扫描 2,000 个安全候选；达到扫描上限明确标记 `scan_limited`。没有向量库、持久代码索引或语义检索质量承诺。记忆和检索结果都是参考资料，不能覆盖宿主策略。

### 中断、取消和恢复

```powershell
equation --state D:\EquationState cancel <任务ID>
equation --state D:\EquationState actions <任务ID>
equation --state D:\EquationState resume <任务ID>
# 只有确实核查了未知动作才执行；该确认不宣称动作成功，也不允许重放
equation --state D:\EquationState reconcile <任务ID> <动作ID> --acknowledge
```

写入前提交意图，之后保存结果；两者之间进程死亡，或工具报告副作用未知，会进入 `needs_reconciliation`，恢复请求不会调用模型或重放该动作。宿主确认后仍保留动作指纹，相同动作不得重新执行；需要后续修改时，模型必须重新观察并针对当前版本提出新动作。恢复使用目标、约束和重新读取的动作证据构造新消息，不重放旧 tool-call 协议。

任务使用 OS 文件锁防止并发执行。预算在请求/工具动作前持久化，恢复不重置调用次数或输出预算；时间从首次执行开始保守计入停机间隔。预算耗尽需要另建经审查的新任务，不能靠反复 `resume` 获得额外预算。崩溃导致用量缺失时记录未知，不估算成零。取消在动作边界检查，不能承诺硬中断在途模型请求或宿主回调；在途动作结束后仍会保存证据。

### 外部 MCP 工具

通过 `run/resume --mcp-config <宿主配置文件>` 接入 **stdio 客户端**，固定协议版本 `2025-06-18`。支持初始化、工具分页发现和文本工具结果；目前不支持远程 HTTP、资源、采样、图像或外部写入工具。

宿主配置必须位于任务可写范围之外；示意如下，程序路径和工具 schema 必须改成你已审查的真实服务器：

```json
{
  "command": ["C:/trusted-mcp/python.exe", "-I", "-u", "C:/trusted-mcp/server.py"],
  "cwd": "C:/trusted-mcp",
  "env": {},
  "timeout": 10,
  "approved_tools": {
    "lookup": {
      "type": "object",
      "properties": {"query": {"type": "string"}},
      "required": ["query"],
      "additionalProperties": false
    }
  }
}
```

- `approved_tools` 是**宿主已审查的只读能力授权**，不是服务器自述的 `readOnlyHint`。只暴露匹配宿主 schema 的工具，模型名称加 `mcp_` 前缀；不在名单内的请求不会到达外部进程。
- 当前接受封闭对象及扁平的 string/integer/number/boolean 参数，不接受嵌套或其他 schema 关键字；schema 不匹配立即拒绝。外部工具与本地工具共用入口授权、动作预算和 `ToolResult`，但不能以此证明外部进程真的只读或被限制到项目目录。
- MCP 程序以固定命令、`shell=False`、显式 cwd/env 启动，不继承整份宿主环境，不从任务目录加载服务器或配置。**服务器本身属于可信宿主执行边界**；其文件/网络权限必须由宿主审查或另行隔离，不能用来绕过原生工具的权限收窄。
- 单帧最多 64 KiB，文本结果最多 16,000 字符；分页、通知数和超时有上限。超时/协议失败关闭连接，不自动重试。关闭只终止直接子进程，不提供恶意进程树隔离；不要配置会遗留后台子进程的服务器。

### 本地任务服务

```powershell
$env:EQUATION_SERVICE_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
equation --state D:\EquationState serve --project demo=D:\MyProject --allow-write
```

只监听 `127.0.0.1:8765`，请求 Host 也必须使用该地址而不是 `localhost`。令牌从环境读取，至少 32 个 ASCII 字符；不记录请求日志或令牌，不接收浏览器 Origin，不提供 CORS。服务只接受启动时配置的项目别名，不能通过请求指定任意源目录、宿主身份、MCP 命令或验收器。默认只读；必须同时有服务端 `--allow-write` 和任务的 `writable: true` 才能修改副本。

所有接口要求 `Authorization: Bearer <令牌>`，JSON 请求体最多 32 KiB：

| 请求 | 作用 |
|---|---|
| `POST /tasks` | 创建任务副本，正文包含 `project`、`goal`，可选 `constraints`、`profile`、`writable`；不自动运行 |
| `POST /tasks/<id>/resume` | 启动/恢复任务；202 表示已调度，409 表示正在运行或没有空闲 worker |
| `GET /tasks/<id>` | 状态、预算、结果和验收有效性 |
| `POST /tasks/<id>/cancel` | 请求在动作边界取消 |
| `GET /tasks/<id>/delivery` | 当前副本变更清单和交付证据 |

```powershell
$headers = @{ Authorization = "Bearer $env:EQUATION_SERVICE_TOKEN" }
$body = @{ project="demo"; goal="检查公开接口" } | ConvertTo-Json
$task = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8765/tasks -Headers $headers -ContentType application/json -Body $body
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8765/tasks/$($task.id)/resume" -Headers $headers
```

默认最多 2 个任务 worker、16 个连接；没有无限任务队列。重启服务不会自动重放任务，需要显式恢复。状态 API 按宿主令牌关联身份过滤，但 CLI 服务面向单一可信本地操作者；没有 TLS、操作系统多租户隔离或公网部署承诺。HTTP 解析和鉴权测试使用内存传输替身，不访问网络；MCP 另有固定本地子进程的实际 stdio 验收。真实在线模型、第三方 MCP 服务器和公网运行不属于本次验证结果。

## 旧入口 API 配置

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

## 旧入口常用命令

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
```

`run_command` 目前仅接受 `python` / `python.exe` 两个固定名称：

- `--version`：查询 Equation 当前解释器版本，不从 PATH 或项目目录查找程序。
- `-m py_compile <单个相对 .py 路径>`：为兼容旧命令保留此写法，实际读取最多 20,000 字节源码，在独立解释器内仅编译、不执行、不产生 `.pyc`。这不是完整的 `py_compile` 命令代理，也不是测试执行器。

允许带引号的空格/中文路径和正反斜杠；拒绝绝对路径、`..`、链接/重定向路径、敏感文件、忽略目录、Windows 特殊路径、额外参数和多文件请求。输入非字符串、空参数、控制字符及非法引号均拒绝。

解释器固定为当前 `sys.executable`，使用 `-I -S -X utf8`，不继承环境变量；源码经标准输入传递，不能作为脚本或模块执行。保留 stdout、stderr、exit code 与超时返回格式。

**2026-09-07 安全收紧：**项目脚本、pytest、所有 Git 命令及模型提供的可执行程序路径暂不允许通过工具执行。这是有意变更，不代表这些开发工具本身不可使用；开发者仍可在 Agent 工具之外自行验证可信项目。未来仅在有明确授权和可靠执行隔离后恢复相应能力。

**边界：**上述检查不是操作系统沙箱，假定宿主解释器可信、工作区没有恶意并发篡改；不防御其他进程在检查与读取之间替换文件或硬链接来源伪装。需要处理敌对工作区时必须使用更强的文件访问/系统隔离，不能将此工具用于执行不可信代码。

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

### 推理档位与预算（11.1）

普通输出与 trace 共用一个执行循环；选档作用于 `--agent-chat` 和 `--agent-chat-trace`，不改变交互式纯聊天或离线规则 Agent。默认 `balanced`，也可在 `.env` 中设置同名变量：

```powershell
$env:EQUATION_INFERENCE_PROFILE="deep"  # fast / balanced / deep
```

| 档位 | 策略偏好 | 模型请求上限（含重试） | 工具尝试上限 | 总时长（秒） | 模型输出字符累计上限 |
|---|---|---:|---:|---:|---:|
| `fast` | 小任务直接行动，保留必要验证 | 6 | 12 | 60 | 8000 |
| `balanced` | 必要时简短规划，检查验收条件与相关回归 | 12 | 24 | 180 | 16000 |
| `deep` | 比较关键方案、分阶段执行，加强失败路径验证 | 20 | 40 | 300 | 32000 |

这些是待实验校准的默认值，不是能力或成功率承诺。三档只改变策略提示与预算，不扩大工具权限，也不强制模型输出固定计划模板。旧函数的 `max_steps=10` 仍作为独立轮数上限；Python 调用方可通过 `profile` 选档、通过 `limits=BudgetLimits(...)` 覆盖预算，配置类型统一位于 `prototype.config`。

- 每次模型请求与工具尝试前检查预算和取消信号；重试共享模型请求额度。适配器关闭 SDK 内部重试，并给请求传入剩余时间。自定义客户端必须保证每次 `create` 只有一次请求尝试且遵守 timeout。
- 上下文上限默认 30000 个消息 JSON 字符；不包含工具 schema，不当作 token 数。先压缩完整历史轮次，仍超限则停止。现有摘要是本地确定性处理，不调用模型。
- 输出上限统计累计模型正文及工具调用文本（ID、类型、名称、参数），不含协议序列化开销；收到响应后检查，超限时不执行其工具。它不是服务端生成或费用的硬上限。
- 连续两轮相同工具批次得到相同结果时停止；在没有新成功观察时重复同一写入也会被拦下。这里只检测明确重复，不宣称能判断所有语义上的无进展。工具失败按实际反馈继续或停止，工具副作用不自动重试。
- Python 调用方可传入 `clock` 与 `cancelled` 回调。时间与取消是动作边界上的协作式检查，不能保证强制中断已经在途的请求或工具；已有动作结果会保留，不自动回滚。

最小 `ChatModelAdapter` 默认不发送 `reasoning_effort` 或 `max_completion_tokens`，不根据模型名称猜测支持情况。Python 调用方如确有服务能力依据，可显式声明 `supported_reasoning_efforts` / `supports_output_limit` 并请求相应设置，再通过 `model_adapter` 接入循环；未声明支持则在请求前拒绝。策略档位不等同于服务端推理强度。

trace 新增 `inference_profile`、`model_settings`、`budget`、`status`、`stop_reason` 和 `verification_status`。模型设置区分请求值、已发送值及未知的实际生效情况；用量仅累计服务返回的记录。只要存在失败请求或缺失 usage，总用量标记未知，`reported_usage` 仅表示已报告部分，不推算费用。

未配置独立验收器时，模型正常结束仍是 `status=unverified` / `stop_reason=model_finished`，答复附未验收提示；轮数耗尽、其他预算停止、无进展、工具拒绝、不完整响应及取消另记停止原因。普通入口仍返回字符串，trace 仍返回 JSON。独立验收与工具结果见下节；假模型测试不代表真实模型表现。

### 工具结果与独立验收（11.2）

- `tools.execute_tool()` 返回 `ToolResult`：`status`、`error_code`、`effects`（`none/applied/unknown`）、`evidence`、`recovery` 和展示文本。在线 tool 消息使用 JSON，恢复判断不解析正文前缀；旧 `dispatch_tool` 与文件/命令函数仍返回文本。
- `read_file` 证据含原始字节 SHA-256；在线 `write_file/replace_text` 必须传 `expected_version`，新建用 `missing`。旧文本入口可省略版本以兼容原用法，但不具备调用前的版本保护；可显式传入版本。
- 修改前检查版本、内容大小和备份路径；冲突时不写入。已有文件备份保留原字节，目标通过临时文件完整替换，保留已有权限位。写入/备份异常标记 `effects=unknown` 并停止本次 Agent 运行，不自动重试；继续前应重新核对目标与备份。只有同一文件的新读取会解除重复修改保护。
- `ask_gpt_with_tools` 和 trace 入口可由宿主传 `verification_plan=verification.VerificationPlan(paths, check, name)`。`check` 接收不可修改的路径→文本快照，返回失败描述元组，空元组表示通过；仅检查计划列出的文件。验收器及其依赖、规则必须位于工具可写范围外，不得从任务目录动态导入，不得执行项目代码。
- 模型提交最终答复时触发宿主验收；失败证据交回模型修复，再次提交时重新验收。验收后复核文件版本，仅通过时标记 `status=verified` / `stop_reason=verification_passed`，trace 记录验收器、文件版本和失败证据。未配置验收器、语法检查成功、模型自称完成均不构成独立验收通过。
- 每次宿主验收占一次工具/动作预算，前后检查时间与取消；验收器必须可信、有限时且无副作用，同步回调不能被强制中断。字节版本检查是乐观冲突检测，不保证抵御敌对并发替换、硬链接或保留全部文件系统 ACL/元数据；验收证据只适用于记录的文件版本。

受控测试使用临时工作区中的加法函数夹具和外部 AST 验收器，不执行项目源码或测试脚本。它验证失败→修复→验收的控制闭环，不是通用 Python 测试执行环境；11.0 命令权限保持不变。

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
命令工具只允许解释器版本查询和受限的单文件语法检查，不执行项目脚本。
&&、||、管道和重定向等危险 shell token 会被拒绝。
命令具有 timeout。
在线工具 Agent 具有轮数、模型/工具调用、时间、上下文与输出预算；推理模式不扩大权限。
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
python -B -c "import ast; from pathlib import Path; files=[p for d in ('prototype','tests','evals') for p in Path(d).rglob('*.py')]; [ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p)) for p in files]; print(f'Syntax OK: {len(files)} Python files')"
```

当前基线：

```text
217 tests: 216 passed, 1 skipped locally (Windows symlink privilege; 2026-09-07)
14/14 offline eval cases passed
33 Python files parsed; Black passed
0.3.0 wheel installed offline in a fresh venv; doctor/create/import smoke passed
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
