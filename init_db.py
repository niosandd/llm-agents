"""Инициализация базы из shop.sql."""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
SQL_PATH = ROOT / "data" / "shop.sql"
DB_PATH = ROOT / "data" / "shop.db"


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SQL_PATH.read_text(encoding="utf-8"))
    conn.close()
    print(f"База создана: {DB_PATH}")


if __name__ == "__main__":
    main()
