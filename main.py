import threading
from db import init_db
from window_tracker import run_window_tracker
from music_tracker import run_music_tracker

def main():
    init_db()

    # Поток 1 — окна
    t1 = threading.Thread(target=run_window_tracker, daemon=True)
    # Поток 2 — музыка
    t2 = threading.Thread(target=run_music_tracker, daemon=True)

    t1.start()
    t2.start()

    print("🚀 Tracker полностью запущен. Ctrl+C для остановки.")

    # Главный поток просто ждёт
    t1.join()
    t2.join()

if __name__ == "__main__":
    main()