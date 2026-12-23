"""Простой RAG: поиск по rules.md и courses.md."""

from __future__ import annotations

from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


def load_docs():
    docs = []
    for name in ("rules.md", "courses.md"):
        path = DATA / name
        if path.exists():
            text = path.read_text(encoding="utf-8")
            # разбиваем на блоки по заголовкам
            for block in text.split("\n## "):
                if block.strip():
                    docs.append({"source": name, "text": block.strip()})
    return docs


DOCS = load_docs()


def search_docs(query: str, top_k: int = 3) -> list[dict]:
    """Простой поиск по ключевым словам в правилах и описаниях курсов."""
    q = query.lower()
    scored = []
    for doc in DOCS:
        text = doc["text"].lower()
        score = sum(1 for word in q.split() if word in text)
        if score:
            scored.append((score, doc))
    scored.sort(key=lambda x: -x[0])
    return [doc for _, doc in scored[:top_k]]
