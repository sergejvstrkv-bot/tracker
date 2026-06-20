import spotipy

from spotipy.oauth2 import SpotifyOAuth

CLIENT_ID = "0956c5653e0c48cfbd52030c006b10cf"
CLIENT_SECRET = "0293157beab0473580de61872dad6db5"

sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri="http://127.0.0.1:8888/callback",
        scope="user-read-currently-playing user-read-playback-state"
    )
)

def get_current_track():
    try:
        current = sp.current_playback()

        if not current or not current.get("item"):
            return None, None, False, 0
        
        track = current["item"]["name"]
        artist = current["item"]["artists"][0]["name"]
        is_playing = current.get("is_playing", False)
        progress = current.get("progress_ms", 0)

        return artist, track, is_playing, progress

    except:
        return None, None, False