import time
import win32gui
import win32process
import psutil

from db import save_session, now_str
from classify import classify

MIN_SECONDS = 3

def get_active_window():
    """
    Возвращает (app_name, window_title).
    app_name — имя процесса, например 'chrome.exe'
    window_title — текст в заголовке окна
    """
    try:
        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return "unknown", ""

        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        if pid <= 0:
            return "unknown", ""

        app_name = psutil.Process(pid).name()
        window_title = win32gui.GetWindowText(hwnd)

        return app_name, window_title
    
    except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError):
        return "unknown", ""


def run_window_tracker():
    """Бесконечный цикл — следит за активным окном."""

    app, title = get_active_window()
    session_start = now_str()
    session_start_time = time.time()

    print("Window tracker запущен")

    while True:
        time.sleep(1)

        current_app, current_title = get_active_window()
        now = time.time()

        # Окно сменилось?
        changed = (current_app != app) or (current_title != title)

        if changed:
            duration = now - session_start_time

            if app != "unknown" and duration >= MIN_SECONDS:
                save_session(
                    started_at=session_start,
                    ended_at=now_str(),
                    duration_sec=duration,
                    source="window",
                    app_name=app,
                    window_title=title,
                    category=classify(app, title)
                )
                print(f"💾 {classify(app)} | {app} | {round(duration)} сек")

                # Начинаем новую сессию
                app = current_app
                title = current_title
                session_start = now_str()
                session_start_time = now