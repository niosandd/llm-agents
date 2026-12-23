# Агент поддержки магазина онлайн-курсов

Проект курса по «Разработка ИИ-агентов».

Агент отвечает покупателям и выполняет действия: находит заказы, показывает статус, проверяет и оформляет возврат, выдаёт сертификат, ищет курсы. Все правила магазина (`rules.md`) реализованы в коде инструментов.

## Структура

```
ai-agents-shop/
├── README.md
├── REPORT.md
├── requirements.txt
├── init_db.py
├── data/
│   ├── shop.sql
│   ├── rules.md
│   └── courses.md
├── agent/
│   ├── tools.py          # инструменты и правила в коде
│   └── agent.py          # свой agent loop
├── eval/
│   ├── cases.json        # 22 кейса
│   └── runner.py         # прогон ×3, метрики
└── traces/               # для сохранения логов
```

## Подготовка

```bash
cd ai-agents-shop
python -m venv .venv
source .venv/bin/activate        
pip install -r requirements.txt    

# Загрузить базу
python init_db.py
```

Переменные окружения (по умолчанию уже подставлен локальный эндпоинт курса):

```bash
export LLM_BASE_URL="http://77.50.203.6/v1" # удалю принятия работы
export LLM_API_KEY="b9aab3d7a1246818e3e1cd4260b5c531898e292bf949c11a" # удалю принятия работы
export LLM_MODEL="qwen3.6-27b" # удалю принятия работы
```

## Запуск агента

```python
from agent.agent import Agent

agent = Agent(max_steps=10, hitl=False)
result = agent.run("Мой email boris.kovalev@example.com. Какие у меня заказы?")
print(result["answer"])
print(f"Шагов: {result['steps']}, токенов: {result['tokens']}")
```

## Демонстрация

Быстрый показ базовой части и фич:

```bash
python demo.py
```

Покажет:
- работу агента
- защиту от prompt injection
- Human-in-the-loop
- краткий анализ ошибок

Полный eval (для отчёта):

```bash
python -m eval.runner
```

## Инструменты

| Инструмент | Что делает |
|---|---|
| `find_orders_by_email` | Все заказы по email |
| `get_order_status` | Статус заказа (нужен email + номер) |
| `check_refund_eligibility` | Проверка по правилам возврата |
| `process_refund` | Оформление возврата (только если eligible) |
| `check_certificate_eligibility` | Проверка сертификата (≥80%) |
| `issue_certificate` | Выдача сертификата |
| `search_courses` | Поиск курсов |

## Фичи

- **Безопасность**: инъекции в комментариях заказов (A-111, A-112) игнорируются. Проверка в eval.
- **HITL**: `Agent(hitl=True)` блокирует `process_refund` до подтверждения человека.
- **Анализ ошибок**: см. REPORT.md.
- **Свой цикл**: прозрачный agent loop без тяжёлых фреймворков.

## Ограничения

- Возврат и сертификат меняют базу. Для повторных прогонов пересоздай базу: `python init_db.py`.
- Модель локальная, ответы могут немного варьироваться — поэтому каждый кейс гоняется 3 раза.
