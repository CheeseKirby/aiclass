# Equation v1 CLI 回归基线

> 建立日期：2026-08-31

本基线用于保护 Equation v1 的现有命令行行为。模块化时允许调整内部实现，但不得无意改变工具名称、参数格式、安全拒绝和主要输出结构。

## 自动验证

在 `equation/` 目录运行：

```powershell
python -m unittest discover -s tests -v
python -m py_compile prototype\main.py prototype\hello.py
```

`tests/test_cli_regression.py` 使用临时项目目录并模拟在线入口，不访问网络、不读取真实密钥，也不修改仓库文件。

## 受保护的行为

| 范围 | 保证 |
|---|---|
| 身份 | 正式名称为 `Equation`，系统指令和启动标题保持一致 |
| 配置 | `--config-status` 只报告配置状态，不输出 API Key |
| 工具 | 六个工具名称和 Tool Schema 保持兼容 |
| 只读 CLI | 文件列表、读取、搜索和 `--tool` 分发可用 |
| 工具协议 | tool call、tool result、history 和离线历史格式可解析 |
| 写操作 | 写入、唯一替换和 `.bak` 备份行为保持有效 |
| Agent 入口 | 在线入口保持任务参数拼接，测试不发起网络请求 |
| 恢复 | 错误分类和 `--mini-agent` 的 JSON 主结构保持稳定 |

## 边界

真实模型质量、网络服务状态和逐字中文文案不属于本基线；这些内容应由后续 Agent Eval 或集成测试覆盖。

2026-09-07 的 11.0 单元有意收紧命令权限，旧脚本/pytest/Git 用法不再放行；允许命令与语法检查行为以 [运行手册](../../equation/README.md) 为准。工具名称、CLI 入口及结果主结构继续兼容，现有离线评测基线未改写。

11.1 补充：在线工具入口共用执行循环，增加推理档位与预算停止；普通返回仍为字符串、trace 仍为 JSON。trace 的模型结束状态为 `unverified`，不再以模型回复表示任务验收完成；`max_steps` 仍保留为轮数上限。配置与限制以运行手册为准。

11.2 补充：旧工具/协议 CLI 继续返回文本；在线 tool 消息改为结构化 JSON，修改要求预期文件版本。未配置验收的模型答复附明确提示；仅宿主独立验收通过时 trace 为 `verified`，不是语法检查或模型自述成功。验收器只能由宿主注入，未新增脚本执行权限或 CLI 动态加载入口。
