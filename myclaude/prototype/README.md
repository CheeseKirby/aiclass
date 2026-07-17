# prototype 代码地图

本目录保存 Mini Code Agent v1 的教学原型。完整安装和运行命令只维护在：

```text
../README.md
```

## 文件

```text
main.py       当前 Agent 原型
hello.py      第一阶段 Python 命令行练习
examples/     Tool call 和文件操作示例
```

## main.py 主要区域

| 区域 | 主要内容 |
|---|---|
| 配置 | 环境变量、限制常量、系统指令 |
| Tool schema | 给 LLM 的工具说明书 |
| 文件工具 | 路径检查、读、写、局部替换 |
| 命令工具 | 参数拆分、白名单、timeout |
| 工具协议 | 参数解析、分发、tool result 和离线历史 |
| Mini Agent | 离线工具选择和总结 |
| 可靠性 | 脱敏日志、错误分类、有限重试 |
| 上下文 | 轮次分组、摘要和压缩 |
| API Agent | Chat Completions tool loop 和 trace |
| CLI | `main()` 中的命令行入口 |

## 当前工具

```text
list_files
read_file
search_text
write_file
replace_text
run_command
```

## 示例文件

| 文件 | 用途 |
|---|---|
| `examples/tool-call-readme.json` | 模拟 read_file tool call |
| `examples/tool-call-search.json` | 模拟 search_text tool call |
| `examples/tool-call-write-demo.json` | 模拟 write_file tool call |
| `examples/tool-call-replace-text.json` | 模拟 replace_text tool call |
| `examples/tool-call-run-command.json` | 模拟 run_command tool call |
| `examples/write-file-demo.txt` | 写文件练习 |
| `examples/replace-text-demo.txt` | 局部替换练习 |
| `examples/mini-agent-demo.txt` | Mini Agent 创建文件示例 |

## 测试对应关系

```text
../tests/test_replace_text.py          局部修改和安全边界
../tests/test_agent_logging.py         日志和参数脱敏
../tests/test_error_recovery.py        错误分类
../tests/test_limited_retry.py         有限重试
../tests/test_context_compaction.py    上下文压缩和协议完整性
```

运行全部测试：

```powershell
cd ..
python -m pytest -q
```

## 下一阶段

当前 `main.py` 是为了教学过程保留的单文件版本。第 9 阶段会在回归测试保护下逐步拆分为：

```text
config
tools
agent
context
logging
cli
```

重构前不删除本文件中的行为，也不改变现有 CLI 接口。