import time
from db import save_session, now_str
from spotify_module import get_current_track


def run_music_tracker():
    last_artist, last_track, last_playing, last_progress = get_current_track()
    session_start = now_str()
    session_start_time = time.time()

    print("🎵 Music tracker запущен")

    while True:
        time.sleep(5)

        artist, track, is_playing, progress = get_current_track()
        now = time.time()

        # Пауза — время не считаем
        if not is_playing:
            session_start_time = now
            last_progress = progress
            continue

        track_changed = track != last_track
        seeked_back = progress < last_progress

        if track_changed or seeked_back:
            duration = now - session_start_time

            if last_track and last_playing and duration >= 3:
                save_session(
                    started_at=session_start,
                    ended_at=now_str(),
                    duration_sec=duration,
                    source="music",
                    artist=last_artist,
                    track=last_track,
                    category="Музыка"
                )
                print(f"💾 {last_artist} - {last_track} ({round(duration)} сек)")

            last_artist = artist
            last_track = track
            session_start = now_str()
            session_start_time = now

        last_playing = is_playing
        last_progress = progress