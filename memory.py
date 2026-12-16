import json
import math
import sqlite3
from typing import List, Tuple
import requests
from config import DB_FILE, PROVIDER, OLLAMA_EMBED_URL, EMBED_MODEL


def init_db() -> None:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fact TEXT NOT NULL,
            embedding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    c.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT DEFAULT 'معلقة',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    conn.commit()
    conn.close()


def _get_embedding(text: str) -> List[float]:
    if PROVIDER != "ollama":
        return []
    try:
        resp = requests.post(
            OLLAMA_EMBED_URL,
            json={"model": EMBED_MODEL, "prompt": text},
            timeout=15,
        )
        if resp.status_code == 200:
            return resp.json().get("embedding", [])
    except Exception:
        pass
    return []


def _cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return dot / (norm1 * norm2)


def save_memory(fact: str) -> str:
    emb = _get_embedding(fact)
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        "INSERT INTO memories (fact, embedding) VALUES (?, ?)",
        (fact, json.dumps(emb) if emb else None),
    )
    conn.commit()
    conn.close()
    mode = "دلالياً" if emb else "في قاعدة البيانات"
    return f"تم حفظ المعلومة {mode}: {fact}"


def search_memory(query: str, top_k: int = 5) -> str:
    query_emb = _get_embedding(query)
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute("SELECT fact, embedding FROM memories").fetchall()
    conn.close()

    if not rows:
        return "الذاكرة فارغة حالياً."

    if query_emb:
        scored: List[Tuple[float, str]] = []
        for fact, emb_json in rows:
            if emb_json:
                score = _cosine_similarity(query_emb, json.loads(emb_json))
                scored.append((score, fact))
        if scored:
            scored.sort(key=lambda x: x[0], reverse=True)
            best = [f"- {fact} (تطابق: {score:.2f})" for score, fact in scored[:top_k] if score > 0.25]
            if best:
                return "أقرب الذكريات ذات الصلة:\n" + "\n".join(best)

    # Smart word-overlap fallback for cloud mode (Groq) without local embeddings
    q_words = set(query.lower().split())
    scored_kw = []
    for fact, _ in rows:
        f_words = set(fact.lower().split())
        overlap = len(q_words & f_words)
        if overlap > 0:
            scored_kw.append((overlap, fact))
    if scored_kw:
        scored_kw.sort(key=lambda x: x[0], reverse=True)
        return "أقرب الذكريات:\n" + "\n".join(f"- {f}" for _, f in scored_kw[:top_k])

    recent = [f"- {fact}" for fact, _ in rows[-top_k:]]
    return "أحدث الذكريات:\n" + "\n".join(recent)


def manage_task(action: str, title: str = "", task_id: int = 0) -> str:
    conn = sqlite3.connect(DB_FILE)
    if action == "add" and title:
        conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        msg = f"تمت إضافة المهمة: {title}"
    elif action == "done" and task_id:
        conn.execute("UPDATE tasks SET status = 'مكتملة' WHERE id = ?", (task_id,))
        msg = f"تم إنجاز المهمة رقم {task_id}"
    else:
        rows = conn.execute("SELECT id, title, status FROM tasks ORDER BY id DESC LIMIT 20").fetchall()
        msg = f"قائمة المهام: {rows}" if rows else "لا توجد مهام مسجلة."
    conn.commit()
    conn.close()
    return msg


def get_context_snapshot(user_query: str) -> str:
    conn = sqlite3.connect(DB_FILE)
    tasks = conn.execute("SELECT id, title, status FROM tasks WHERE status != 'مكتملة'").fetchall()
    conn.close()
    relevant_memories = search_memory(user_query, top_k=5)
    return f"{relevant_memories}\n\nالمهام النشطة الحالية: {tasks}"
