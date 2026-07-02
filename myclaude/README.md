# myclaude 实践项目

这里放学习实践代码，也就是课程里逐步实现的 mini Claude / mini Codex 原型。

课程文档放在：

```text
../class/
```

## 当前阶段

当前是第 1 阶段：

```text
命令行 GPT 聊天工具
```

当前代码：

```text
prototype/main.py
```

它只做一件事：

```text
用户在终端输入一句话
-> 程序调用 OpenAI Responses API
-> 程序把 GPT 的回答打印出来
```

现在还没有：

```text
read_file
list_files
search_text
write_file
run_command
agent loop
```

## 如何学习

先看课程：

```text
../class/docs/planning-phase.md
../class/ROADMAP.md
```

再到本目录运行代码。

## 安装依赖

在 `myclaude` 目录运行：

```powershell
python -m pip install -r requirements.txt
```

如果你的电脑没有 `python` 命令，可以先安装 Python，或者在 Codex 环境里使用它提示的 Python 路径。

## 设置 API key

PowerShell 示例：

```powershell
$env:OPENAI_API_KEY="你的 API key"
```

可选：指定模型。

```powershell
$env:OPENAI_MODEL="gpt-5.5"
```

## 运行

在 `myclaude` 目录运行：

```powershell
python prototype/main.py
```

输入示例：

```text
你好，请用一句话解释什么是 API
```

退出：

```text
exit
```

