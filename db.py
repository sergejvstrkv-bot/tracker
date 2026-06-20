import sqlite3
from datetime import datetime

DB_NAME = "activity.db"


def get_connection():
    """Открывает соединение с базой."""
    return sqlite3.connect(DB_NAME)


def init_db():
    """Создаёт таблицу, если её ещё нет."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        started_at   TEXT NOT NULL,
        ended_at     TEXT NOT NULL,
        duration_sec REAL NOT NULL,
        source       TEXT NOT NULL,
        app_name     TEXT,
        window_title TEXT,
        category     TEXT,
        artist       TEXT,
        track        TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_session(started_at, ended_at, duration_sec, source,
                 app_name=None, window_title=None, category=None,
                 artist=None, track=None):
    """Сохраняет одну сессию в базу."""
    if duration_sec < 3:  # слишком короткие не сохраняем
        return

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO sessions (
            started_at, ended_at, duration_sec, source,
            app_name, window_title, category, artist, track
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        started_at, ended_at, duration_sec, source,
        app_name, window_title, category, artist, track
    ))

    conn.commit()
    conn.close()


def now_str():
    """Текущее время в удобном формате."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")