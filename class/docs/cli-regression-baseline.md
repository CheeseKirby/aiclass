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
