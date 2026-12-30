# db.py
# Слой работы с SQLite для StudyFlow.
# База лежит в файле studyflow.db рядом с app.py.
# Прогресс и достижения сохраняются между перезапусками сервера.

import os
import sqlite3
import time

from content import ACHIEVEMENTS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "studyflow.db")

DEFAULT_PET_NAME = "Кодик"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Создать таблицы и начальные записи, если их нет."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'todo',
            created_at INTEGER NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS lessons_done (
            lesson_id TEXT PRIMARY KEY,
            done_at INTEGER NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS achievements (
            achievement_id TEXT PRIMARY KEY,
            unlocked_at INTEGER NOT NULL
        )
        """
    )

    defaults = {
        "xp": "0",
        "pet_name": DEFAULT_PET_NAME,
        "focus_minutes": "0",
        "focus_sessions": "0",
    }
    for key, value in defaults.items():
        cur.execute(
            "INSERT OR IGNORE INTO meta (key, value) VALUES (?, ?)",
            (key, value),
        )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------
# Метаданные
# ---------------------------------------------------------------
def _get_meta(conn, key, default=None):
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def _set_meta(conn, key, value):
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value)),
    )


def get_xp():
    conn = get_conn()
    try:
        return int(_get_meta(conn, "xp", "0"))
    finally:
        conn.close()


def add_xp(amount):
    conn = get_conn()
    try:
        current = int(_get_meta(conn, "xp", "0"))
        new_value = current + int(amount)
        _set_meta(conn, "xp", new_value)
        conn.commit()
        return new_value
    finally:
        conn.close()


def get_focus_minutes():
    conn = get_conn()
    try:
        return int(_get_meta(conn, "focus_minutes", "0"))
    finally:
        conn.close()


def add_focus_minutes(minutes):
    conn = get_conn()
    try:
        current = int(_get_meta(conn, "focus_minutes", "0"))
        new_value = current + int(minutes)
        _set_meta(conn, "focus_minutes", new_value)
        conn.commit()
        return new_value
    finally:
        conn.close()


def get_focus_sessions():
    conn = get_conn()
    try:
        return int(_get_meta(conn, "focus_sessions", "0"))
    finally:
        conn.close()


def add_focus_session(count=1):
    conn = get_conn()
    try:
        current = int(_get_meta(conn, "focus_sessions", "0"))
        new_value = current + int(count)
        _set_meta(conn, "focus_sessions", new_value)
        conn.commit()
        return new_value
    finally:
        conn.close()


def get_pet():
    conn = get_conn()
    try:
        name = _get_meta(conn, "pet_name", DEFAULT_PET_NAME)
        xp = int(_get_meta(conn, "xp", "0"))
    finally:
        conn.close()

    level = 1 + xp // 50
    into_level = xp % 50
    if into_level < 15:
        mood = "спокоен"
    elif into_level < 35:
        mood = "в тонусе"
    else:
        mood = "готов к новому уровню"

    return {"name": name, "level": level, "mood": mood}


def rename_pet(name):
    conn = get_conn()
    try:
        _set_meta(conn, "pet_name", name[:24])
        conn.commit()
        return get_pet()
    finally:
        conn.close()


# ---------------------------------------------------------------
# Задачи
# ---------------------------------------------------------------
def list_tasks():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, title, status FROM tasks ORDER BY id ASC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def add_task(title):
    title = (title or "").strip()[:200]
    if not title:
        raise ValueError("Пустой заголовок")

    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO tasks (title, status, created_at) VALUES (?, 'todo', ?)",
            (title, int(time.time())),
        )
        conn.commit()
        return {"id": cur.lastrowid, "title": title, "status": "todo"}
    finally:
        conn.close()


def count_tasks_done():
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE status = 'done'"
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def move_task(task_id, status):
    if status not in ("todo", "doing", "done"):
        raise ValueError("Неверный статус")

    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT id, status FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        if not row:
            return None, False

        was_done = row["status"] == "done"
        conn.execute(
            "UPDATE tasks SET status = ? WHERE id = ?", (status, task_id)
        )
        conn.commit()

        awarded = False
        if status == "done" and not was_done:
            add_xp(10)
            awarded = True

        return True, awarded
    finally:
        conn.close()


def delete_task(task_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------
# Пройденные уроки
# ---------------------------------------------------------------
def list_lessons_done():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT lesson_id FROM lessons_done").fetchall()
        return [row["lesson_id"] for row in rows]
    finally:
        conn.close()


def count_lessons_done():
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM lessons_done"
        ).fetchone()
        return row["c"]
    finally:
        conn.close()


def mark_lesson_done(lesson_id):
    conn = get_conn()
    try:
        existing = conn.execute(
            "SELECT lesson_id FROM lessons_done WHERE lesson_id = ?",
            (lesson_id,),
        ).fetchone()
        if existing:
            return False

        conn.execute(
            "INSERT INTO lessons_done (lesson_id, done_at) VALUES (?, ?)",
            (lesson_id, int(time.time())),
        )
        conn.commit()
        return True
    finally:
        conn.close()


# ---------------------------------------------------------------
# Достижения
# ---------------------------------------------------------------
def list_achievements():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT achievement_id FROM achievements ORDER BY unlocked_at ASC"
        ).fetchall()
        return [row["achievement_id"] for row in rows]
    finally:
        conn.close()


def _unlock_achievement(conn, achievement_id):
    existing = conn.execute(
        "SELECT achievement_id FROM achievements WHERE achievement_id = ?",
        (achievement_id,),
    ).fetchone()
    if existing:
        return False

    conn.execute(
        "INSERT INTO achievements (achievement_id, unlocked_at) VALUES (?, ?)",
        (achievement_id, int(time.time())),
    )
    conn.commit()
    return True


def check_and_unlock_achievements():
    """
    Проверить правила и выдать новые достижения.
    Возвращает список словарей новых достижений (id, title, description, xp).
    XP за достижение начисляется ТОЛЬКО при первом открытии.
    """
    unlocked = set(list_achievements())
    new_achievements = []

    lessons_count = count_lessons_done()
    tasks_done = count_tasks_done()
    focus_minutes = get_focus_minutes()
    focus_sessions = get_focus_sessions()
    pet_level = get_pet()["level"]

    rules = [
        ("first_lesson", lessons_count >= 1),
        ("first_task_done", tasks_done >= 1),
        ("first_focus_session", focus_sessions >= 1),
        ("five_lessons", lessons_count >= 5),
        ("five_tasks_done", tasks_done >= 5),
        ("focus_100", focus_minutes >= 100),
        ("level_3", pet_level >= 3),
    ]

    conn = get_conn()
    try:
        for ach_id, condition in rules:
            if condition and ach_id not in unlocked:
                if _unlock_achievement(conn, ach_id):
                    for a in ACHIEVEMENTS:
                        if a["id"] == ach_id:
                            new_achievements.append(a)
                            break
    finally:
        conn.close()

    for a in new_achievements:
        add_xp(a.get("xp", 0))

    return new_achievements


def reset_all():
    """Полностью очистить прогресс (для отладки)."""
    conn = get_conn()
    try:
        conn.execute("DELETE FROM tasks")
        conn.execute("DELETE FROM lessons_done")
        conn.execute("DELETE FROM achievements")
        conn.execute("DELETE FROM meta")
        conn.commit()

        cur = conn.cursor()
        defaults = {
            "xp": "0",
            "pet_name": DEFAULT_PET_NAME,
            "focus_minutes": "0",
            "focus_sessions": "0",
        }
        for key, value in defaults.items():
            cur.execute(
                "INSERT INTO meta (key, value) VALUES (?, ?)",
                (key, value),
            )
        conn.commit()
    finally:
        conn.close()