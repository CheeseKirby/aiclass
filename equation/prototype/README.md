# prototype 代码地图

完整安装和运行命令只维护在 `../README.md`。

## 模块

| 文件 | 职责 |
|---|---|
| `config.py` | 路径、限制、环境变量、模型客户端和安全错误文本 |
| `tools.py` | Tool Schema、文件安全、读写搜索、受限命令和工具协议 |
| `agent_logging.py` | 日志脱敏、结果状态、恢复分类和 JSONL 事件 |
| `context.py` | 消息统计、完整轮次分组、摘要和压缩 |
| `agent.py` | 离线 Agent、有限重试、模型调用和 Agent loop |
| `cli.py` | CLI 参数分发、文件协议命令和交互循环 |
| `main.py` | 保留 v1 导入名称并转发到 `cli.main()` |
| `hello.py` | Python 入门练习 |
| `examples/` | 工具调用和文件操作示例 |

依赖保持单向：`cli -> agent -> context -> agent_logging -> tools -> config`。部分模块会直接依赖更底层模块，但底层模块不会反向导入上层。

## 当前工具

```text
list_files
read_file
search_text
write_file
replace_text
run_command
```

## 测试

```text
../tests/test_cli_regression.py        v1 CLI 兼容
../tests/test_module_boundaries.py     模块所有权与依赖方向
../tests/test_eval_seeds.py            eval seed 格式与安全约束
../tests/test_eval_runner.py           隔离执行、分级与报告
../tests/test_replace_text.py          局部修改和安全边界
../tests/test_agent_logging.py         日志和参数脱敏
../tests/test_error_recovery.py        错误分类
../tests/test_limited_retry.py         有限重试
../tests/test_context_compaction.py    上下文压缩和协议完整性
```
