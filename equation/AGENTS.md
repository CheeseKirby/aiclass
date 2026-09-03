# Equation 开发约定

本目录包含 Equation 的产品代码。Equation 是一个模块化 Python Coding Agent，目标是形成完整的 Agent runtime、评测、检索、工具协议、持久执行和部署能力。

## 质量要求

- 保持实现精简、清晰和可测试。
- 优先标准库和必要依赖，避免过早引入复杂框架。
- 模块保持单向依赖，配置只有一个权威来源。
- 文件操作必须限制在项目目录。
- 命令执行必须使用白名单、`shell=False` 和 timeout。
- 敏感文件和凭据不得进入工具结果、日志或测试 fixture。
- 有副作用操作不得盲目重试。
- 测试不得访问网络、真实密钥或修改仓库文件。

## 目录

```text
prototype/  当前 Agent runtime
tests/      单元测试、回归测试和架构约束
evals/      Agent 评测任务数据
```

`prototype/main.py` 是兼容入口；实现应放在职责模块中，不得重新堆回单文件。

## 开发流程

1. 查看 `../class/ROADMAP.md`。
2. 明确最小阶段成果和安全风险。
3. 只修改必要文件。
4. 运行完整测试、语法和差异检查。
5. 完成阶段后更新 `../class/notes/learning-log.md`。
