# prototype 代码地图

安装、运行与验证命令只维护在 [`../README.md`](../README.md)；模块依赖的权威说明见 [`../../class/docs/module-boundaries.md`](../../class/docs/module-boundaries.md)。本文件只解释代码目录，不重复运行手册。

## 模块

依赖保持单向，由 `tests/test_module_boundaries.py` 自动检查；完整依赖方向见 [模块边界](../../class/docs/module-boundaries.md) 中的 DAG。

| 文件 | 职责 |
|---|---|
| `config.py` | 路径、限制、推理档位/预算契约、环境变量、模型客户端和安全错误文本 |
| `tools.py` | 原生工具结果、版本冲突与文件安全、读写搜索、受限命令和旧文本协议适配 |
| `agent_logging.py` | 日志脱敏、结果状态、恢复分类和 JSONL 事件 |
| `context.py` | 消息统计、完整轮次分组、摘要和上下文压缩 |
| `inference.py` | 每任务预算、Chat 模型适配、显式参数能力与用量反馈 |
| `verification.py` | 宿主可信验收器、只读快照和验收版本复核 |
| `agent.py` | 离线 Agent、有限重试、共享在线工具循环、验收反馈及停止判断 |
| `memory.py` | SQLite 分层笔记、任务/动作存储、锁和带来源的项目检索 |
| `runtime.py` | 隔离任务副本、授权网关、持久预算、安全恢复与变更交付 |
| `mcp.py` | 宿主配置的只读外部 stdio 工具、固定协议与输入/输出边界 |
| `service.py` | 固定项目别名、令牌鉴权、任务调度和本地 HTTP 服务 |
| `app.py` | 可安装 `equation` 入口、任务/记忆/诊断与服务命令 |
| `cli.py` | CLI 参数分发、文件协议命令、错误展示和交互循环 |
| `main.py` | 保留 v1 导入名称并转发到 `cli.main()` |
| `hello.py` | Python 入门示例（不参与工具链） |
| `examples/` | 工具调用和文件操作示例 |

## 当前原生工具

```text
list_files
read_file
search_text
write_file
replace_text
run_command
```

在线循环另有项目检索与记忆召回（`retrieve_project` / `recall_memory`），以及经宿主批准的只读外部 MCP 工具；具体权限边界见运行手册。

## 测试

全部离线、不访问真实密钥或外部网络，不修改仓库文件：

```text
tests/test_cli_regression.py        v1 CLI 兼容
tests/test_module_boundaries.py     模块所有权与文档 DAG
tests/test_command_safety.py        命令边界与危险拒绝
tests/test_replace_text.py          局部修改和安全边界
tests/test_agent_logging.py         日志和参数脱敏
tests/test_error_recovery.py        错误分类与恢复建议
tests/test_limited_retry.py         有限重试与预算
tests/test_context_compaction.py    上下文压缩和协议完整性
tests/test_inference.py             三档策略、统一循环与停止语义
tests/test_tool_results.py          结构化工具结果与冲突检测
tests/test_verification.py          宿主验收与版本复核
tests/test_memory_runtime.py        分层记忆、来源失效与任务恢复
tests/test_interfaces.py            本地服务鉴权/参数/大小/取消竞态
tests/test_eval_seeds.py            eval seed 格式与安全约束
tests/test_eval_runner.py           隔离执行、分级与报告
```

验证入口统一见 `../README.md` 的“验证”一节。
