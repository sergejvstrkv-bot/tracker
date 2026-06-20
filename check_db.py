import sqlite3

conn = sqlite3.connect("activity.db")
cur = conn.cursor()

cur.execute("SELECT started_at, app_name, category, duration_sec FROM sessions")
for row in cur.fetchall():
    print(row)

conn.close()