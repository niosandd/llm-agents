"""Простой чат-интерфейс с агентом."""

from .agent import Agent


def main():
    agent = Agent(max_steps=8)
    print("Чат с агентом поддержки. Выход — пустая строка.\n")
    while True:
        try:
            text = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            break
        result = agent.run(text)
        print(f"Агент: {result['answer']}\n")


if __name__ == "__main__":
    main()
