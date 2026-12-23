"""Мультиагентность: два простых агента вместо одного."""

from .agent import Agent


class LookupAgent(Agent):
    """Только поиск информации (заказы, курсы)."""
    def __init__(self):
        super().__init__(max_steps=6)
        # можно ограничить инструменты, но для простоты используем те же


class ActionAgent(Agent):
    """Только действия (возврат, сертификат)."""
    def __init__(self):
        super().__init__(max_steps=6)


class MultiAgent:
    """Оркестратор: сначала lookup, потом action если нужно."""

    def __init__(self):
        self.lookup = LookupAgent()
        self.action = ActionAgent()

    def run(self, task: str) -> dict:
        # Сначала всегда lookup
        info = self.lookup.run(task)
        # Если в задаче есть действие — передаём результат action-агенту
        if any(w in task.lower() for w in ["верни", "возврат", "сертификат", "оформи"]):
            follow = f"Контекст: {info['answer'][:300]}\n\nЗадача: {task}"
            action = self.action.run(follow)
            return {
                "answer": action["answer"],
                "trace": info.get("trace", []) + action.get("trace", []),
                "tokens": info.get("tokens", 0) + action.get("tokens", 0),
                "steps": info.get("steps", 0) + action.get("steps", 0),
                "agents": ["lookup", "action"],
            }
        return {**info, "agents": ["lookup"]}
