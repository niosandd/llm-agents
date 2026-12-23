"""Песочница: ограничения того, что агент может делать."""

import os
from pathlib import Path

ALLOWED_PATHS = {
    Path(__file__).parent.parent / "data" / "shop.db",
}


def sandbox_check(path: str) -> bool:
    """Разрешён ли доступ к пути."""
    p = Path(path).resolve()
    return any(p == allowed.resolve() for allowed in ALLOWED_PATHS)


def what_is_unavailable() -> dict:
    """Что агенту недоступно (для отчёта)."""
    return {
        "filesystem": "только data/shop.db",
        "network": "только вызов LLM API",
        "arbitrary_sql": "нет, только через подготовленные инструменты",
        "os_commands": "нет",
        "env_secrets": "нет доступа к переменным окружения кроме LLM_*",
    }
