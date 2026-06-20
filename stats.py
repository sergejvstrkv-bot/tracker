import sqlite3
from datetime import datetime, timedelta

DB_NAME = "activity.db"


def format_time(seconds):
  """Превращает секунды в '2ч 15м 30с'."""
  seconds = int(seconds or 0)
  h = seconds // 3600
  m = (seconds % 3600) // 60
  s = seconds % 60
  return f"{h}ч {m}м {s}с"


def get_period_range(period):
    """
    Возвращает (start, end) для периода.
    period: 'today', 'week', 'month', 'year'
    """
    now = datetime.now()

    if period == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now

    elif period == "week":
        # Неделя с понедельника
        start = now - timedelta(days=now.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now

    elif period == "month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = now

    elif period == "year":
        start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        end = now

    else:
        raise ValueError("period должен быть: today, week, month, year")

    # Формат для SQL: '2026-06-19 00:00:00'
    return (
        start.strftime("%Y-%m-%d %H:%M:%S"),
        end.strftime("%Y-%m-%d %H:%M:%S")
    )


def show_apps_stats(period="today"):
    """Показывает топ приложений за период."""
    start, end = get_period_range(period)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        SELECT category, app_name, SUM(duration_sec)
        FROM sessions
        WHERE source = 'window'
          AND started_at >= ?
          AND started_at <= ?
        GROUP BY category, app_name
        ORDER BY SUM(duration_sec) DESC
    """, (start, end))

    rows = cur.fetchall()
    conn.close()

    titles = {
        "today": "СЕГОДНЯ",
        "week": "НЕДЕЛЯ",
        "month": "МЕСЯЦ",
        "year": "ГОД"
    }

    print(f"\n📊 ПРИЛОЖЕНИЯ — {titles.get(period, period.upper())}\n")
    print(f"Период: {start} → {end}\n")

    total = 0
    for category, app_name, seconds in rows:
        total += seconds or 0
        print(f"{category:10} | {app_name:20} | {format_time(seconds)}")

    print("\n------------------")
    print("Всего:", format_time(total))


def show_music_stats(period="today"):
    """Показывает топ музыки за период."""
    start, end = get_period_range(period)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        SELECT artist, track, SUM(duration_sec)
        FROM sessions
        WHERE source = 'music'
          AND started_at >= ?
          AND started_at <= ?
        GROUP BY artist, track
        ORDER BY SUM(duration_sec) DESC
        LIMIT 10
    """, (start, end))

    rows = cur.fetchall()
    conn.close()

    print(f"\n🎵 МУЗЫКА — {period.upper()}\n")

    for artist, track, seconds in rows:
        print(f"{artist} - {track}: {format_time(seconds)}")


def show_categories_stats(period="year"):
    """Сводка по категориям — для 'итогов года'."""
    start, end = get_period_range(period)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        SELECT category, SUM(duration_sec)
        FROM sessions
        WHERE source = 'window'
          AND started_at >= ?
          AND started_at <= ?
        GROUP BY category
        ORDER BY SUM(duration_sec) DESC
    """, (start, end))

    rows = cur.fetchall()
    conn.close()

    total = sum(s or 0 for _, s in rows) or 1

    print(f"\n📈 КАТЕГОРИИ — {period.upper()}\n")

    for category, seconds in rows:
        percent = (seconds / total) * 100
        print(f"{category:10} | {format_time(seconds)} | {percent:.1f}%")


if __name__ == "__main__":
    # Можно менять период: today, week, month, year
    show_apps_stats("today")
    show_categories_stats("today")
    show_music_stats("today")

def show_year_wrapped(year=None):
    """
    Красивые итоги за год — как Spotify Wrapped.
    year — например 2026. Если None — текущий год.
    """
    if year is None:
        year = datetime.now().year

    start = f"{year}-01-01 00:00:00"
    end = f"{year}-12-31 23:59:59"

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Всего времени за ПК
    cur.execute("""
        SELECT SUM(duration_sec) FROM sessions
        WHERE source = 'window' AND started_at >= ? AND started_at <= ?
    """, (start, end))
    total_pc = cur.fetchone()[0] or 0

    # Топ приложение
    cur.execute("""
                SELECT app_name, SUM(duration_sec) FROM sessions
                WHERE source = 'window' AND started_at >= ? AND started_at <= ?
                GROUP BY app_name ORDER BY SUM(duration_sec) DESC LIMIT 1
    """, (start, end))
    top_app = cur.fetchone()

    # Топ категория
    cur.execute("""
                SELECT artist, SUM(duration_sec) FROM sessions
                WHERE source = 'window' AND started_at >= ? AND started_at <= ?
                GROUP BY category ORDER BY SUM(duration_sec) DESC LIMIT 1
    """, (start, end))
    top_cat = cur.fetchone()

    # Топ артист
    cur.execute("""
        SELECT artist, SUM(duration_sec) FROM sessions
        WHERE source = 'music' AND started_at >= ? AND started_at <= ?
        GROUP BY artist ORDER BY SUM(duration_sec) DESC LIMIT 1
    """, (start, end))
    top_artist = cur.fetchone()

    conn.close()

    print(f"\n🎉 ИТОГИ {year}\n")
    print(f"Всего за ПК:     {format_time(total_pc)}")
    if top_cat:
        print(f"Главная категория: {top_cat[0]} ({format_time(top_cat[1])})")
    if top_app:
        print(f"Главное приложение: {top_app[0]} ({format_time(top_app[1])})")
    if top_artist:
        print(f"Главный артист:    {top_artist[0]} ({format_time(top_artist[1])})")