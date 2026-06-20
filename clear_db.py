import sqlite3

conn = sqlite3.connect("activity.db")
cur = conn.cursor()

cur.execute("DELETE FROM activity")

conn.commit()
conn.close()

print("База очищена")