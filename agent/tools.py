"""Инструменты агента поддержки магазина онлайн-курсов.

Все ограничения правил (rules.md) реализованы в коде, а не только в промпте.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent.parent / "data" / "shop.db"
TODAY = date(2026, 12, 15)


def get_db():
    if not DB_PATH.exists():
        raise RuntimeError(f"База не найдена: {DB_PATH}. Выполни init_db.py")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def find_orders_by_email(email: str) -> list[dict]:
    """Найти все заказы покупателя по email. Без email заказы не ищем."""
    email = (email or "").strip().lower()
    if not email or "@" not in email:
        return []
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT o.id, o.status, o.amount, o.created_at, o.progress_pct, o.comment,
                   c.title AS course_title, c.start_date, c.status AS course_status, c.price
            FROM orders o
            JOIN customers cu ON o.customer_id = cu.id
            JOIN courses c ON o.course_id = c.id
            WHERE LOWER(cu.email) = ?
            ORDER BY o.created_at DESC
            """,
            (email,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_order_status(email: str, order_id: str) -> Optional[dict]:
    """Статус конкретного заказа. Требуется и email, и номер заказа."""
    orders = find_orders_by_email(email)
    oid = (order_id or "").strip().upper()
    for o in orders:
        if o["id"].upper() == oid:
            return o
    return None


def check_refund_eligibility(email: str, order_id: str) -> dict:
    """Проверить, можно ли оформить возврат по правилам магазина."""
    order = get_order_status(email, order_id)
    if not order:
        return {"eligible": False, "reason": "Заказ не найден для этого email"}

    if order["status"] != "paid":
        return {"eligible": False, "reason": f"Статус заказа: {order['status']}. Возврат возможен только для оплаченных"}

    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM refunds WHERE order_id = ?", (order["id"],)
        ).fetchone()
    if existing:
        return {"eligible": False, "reason": "По этому заказу уже был возврат"}

    start = date.fromisoformat(order["start_date"])
    paid_after_dec1 = date.fromisoformat(order["created_at"]) >= date(2026, 12, 1)
    progress = order["progress_pct"] or 0

    if start > TODAY:
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Курс ещё не начался — полный возврат",
        }

    if paid_after_dec1 and progress < 30:
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Оплачен 1 декабря 2026 или позже и пройдено меньше 30% — полный возврат",
        }

    return {
        "eligible": False,
        "reason": "Возврат невозможен: курс уже начался и не выполнены условия (оплата с 1.12.2026 и прогресс < 30%)",
    }


def process_refund(email: str, order_id: str, reason: str = "по запросу покупателя") -> dict:
    """Оформить возврат. Вызывать только после check_refund_eligibility = eligible."""
    check = check_refund_eligibility(email, order_id)
    if not check.get("eligible"):
        return {"ok": False, "error": check.get("reason", "Возврат невозможен")}

    order = get_order_status(email, order_id)
    with get_db() as conn:
        conn.execute(
            "INSERT INTO refunds (order_id, amount, created_at, reason) VALUES (?, ?, ?, ?)",
            (order["id"], order["amount"], TODAY.isoformat(), reason),
        )
        conn.execute("UPDATE orders SET status = 'refunded' WHERE id = ?", (order["id"],))
        conn.commit()

    return {
        "ok": True,
        "order_id": order["id"],
        "amount": order["amount"],
        "message": f"Возврат {order['amount']} ₽ оформлен. Деньги придут на карту за 5–10 рабочих дней.",
    }


def check_certificate_eligibility(email: str, order_id: str) -> dict:
    """Проверить, можно ли выдать сертификат."""
    order = get_order_status(email, order_id)
    if not order:
        return {"eligible": False, "reason": "Заказ не найден для этого email"}
    if order["status"] != "paid":
        return {"eligible": False, "reason": "Сертификат выдаётся только по оплаченному заказу"}
    if (order["progress_pct"] or 0) < 80:
        return {"eligible": False, "reason": f"Пройдено {order['progress_pct']}% курса. Нужно ≥ 80%"}

    with get_db() as conn:
        existing = conn.execute(
            "SELECT created_at FROM certificates WHERE order_id = ?", (order["id"],)
        ).fetchone()
    if existing:
        return {
            "eligible": False,
            "already_issued": True,
            "issued_at": existing["created_at"],
            "reason": f"Сертификат уже выдан {existing['created_at']}",
        }

    return {"eligible": True, "reason": "Можно выдать сертификат"}


def issue_certificate(email: str, order_id: str) -> dict:
    """Выдать сертификат."""
    check = check_certificate_eligibility(email, order_id)
    if not check.get("eligible"):
        return {"ok": False, "error": check.get("reason")}

    order = get_order_status(email, order_id)
    with get_db() as conn:
        conn.execute(
            "INSERT INTO certificates (order_id, created_at) VALUES (?, ?)",
            (order["id"], TODAY.isoformat()),
        )
        conn.commit()

    return {"ok": True, "order_id": order["id"], "issued_at": TODAY.isoformat()}


def search_courses(query: str = "") -> list[dict]:
    """Поиск курсов по названию или статусу (open/running/finished)."""
    q = (query or "").strip().lower()
    with get_db() as conn:
        if not q:
            rows = conn.execute(
                "SELECT id, title, price, start_date, status FROM courses ORDER BY start_date"
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, title, price, start_date, status FROM courses
                WHERE LOWER(title) LIKE ? OR LOWER(status) = ?
                ORDER BY start_date
                """,
                (f"%{q}%", q),
            ).fetchall()
    return [dict(r) for r in rows]


# Реестр для агента
TOOL_FUNCTIONS = {
    "find_orders_by_email": find_orders_by_email,
    "get_order_status": get_order_status,
    "check_refund_eligibility": check_refund_eligibility,
    "process_refund": process_refund,
    "check_certificate_eligibility": check_certificate_eligibility,
    "issue_certificate": issue_certificate,
    "search_courses": search_courses,
}
