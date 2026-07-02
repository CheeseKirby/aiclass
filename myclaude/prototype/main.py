import os
import sys


SYSTEM_INSTRUCTIONS = (
    "你是一个耐心的中文编程学习助手。"
    "回答要简洁，尽量用初学者能理解的方式解释。"
)


def load_openai_client():
    try:
        from openai import OpenAI
    except ImportError:
        print("缺少 openai 包。请先运行：")
        print("python -m pip install -r requirements.txt")
        sys.exit(1)

    if not os.getenv("OPENAI_API_KEY"):
        print("缺少 OPENAI_API_KEY 环境变量。")
        print("PowerShell 示例：")
        print('$env:OPENAI_API_KEY="你的 API key"')
        sys.exit(1)

    return OpenAI()


def ask_gpt(client, model, history, user_text):
    history.append({"role": "user", "content": user_text})

    response = client.responses.create(
        model=model,
        input=history,
        store=False,
    )

    history += response.output
    return response.output_text


def main():
    model = os.getenv("OPENAI_MODEL", "gpt-5.5")
    client = load_openai_client()
    history = [{"role": "developer", "content": SYSTEM_INSTRUCTIONS}]

    print("Mini Code Agent - 第 1 阶段：命令行 GPT 聊天")
    print("输入 exit 或 quit 退出。")
    print(f"当前模型：{model}")

    while True:
        user_text = input("\n你> ").strip()
        if user_text.lower() in {"exit", "quit"}:
            print("再见。")
            break
        if not user_text:
            continue

        try:
            answer = ask_gpt(client, model, history, user_text)
        except Exception as exc:
            print(f"调用 GPT 失败：{exc}")
            continue

        print(f"\nGPT> {answer}")


if __name__ == "__main__":
    main()
