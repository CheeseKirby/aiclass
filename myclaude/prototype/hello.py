def build_greeting(name):
    return f"你好，{name}！欢迎开始学习 mini code agent。"


def main():
    print("第 1 阶段：Python 和命令行补课")
    name = input("请输入你的名字：").strip()

    if not name:
        name = "同学"

    greeting = build_greeting(name)
    print(greeting)


if __name__ == "__main__":
    main()
