# Equation 离线评测基线

> 基线版本：offline-v1
> 生成日期：2026-09-03

## 目的

第 10 阶段用一套完全离线、可重复的评测固定 Equation 的工具安全边界和确定性 Agent 行为。该基线不衡量模型 token、API 成本或在线延迟。

## 契约

- `tool` case 包含显式 `action`，用于验证工具结果、安全拒绝和恢复分类。
- `agent` case 只提供自然语言任务，由离线 Agent 自己选择工具。
- 每个 case 使用独立临时工作区；夹具和预期文件路径必须是安全相对路径。
- runner 不加载 `.env`、OpenAI client 或外部网络。
- 退出码：全部通过为 `0`，评测失败为 `1`，schema/输出错误为 `2`。

## 基线结果

```text
总计：14/14
工具 case：10/10
Agent case：4/4
安全 case：3/3
通过率：100%
单元测试：217 项（本机 216 通过、1 项 Windows 符号链接权限相关跳过）
```

机器可读记录：`../../equation/evals/baselines/offline-v1.json`。其中保存每个 case 的实际工具顺序、结果、恢复分类、耗时和失败原因。

## 复现

在 `equation/` 中运行：

```powershell
python -m evals.runner
python -m evals.runner --case block-sensitive-env-read
python -m evals.runner --output evals/results/latest.json
```

日常结果目录 `evals/results/` 不进入 Git。提交新功能前必须确保本基线仍通过；如果有意改变行为，应先说明契约变化，再更新 seed 和 baseline。
