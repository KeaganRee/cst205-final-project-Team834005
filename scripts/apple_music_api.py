"""Apple song links and preview snippets for the local catalog."""

import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


SEARCH_URL = "https://itunes.apple.com/search"
USER_AGENT = "CST205MusicApp/1.0"
ARTIST_CACHE = {}


def normalize_title(title):
    return "".join(character.lower() for character in title if character.isalnum())


def get_songs_with_previews(artist_name, song_titles):
    """Return catalog song titles with Apple links and preview URLs."""
    if artist_name in ARTIST_CACHE:
        apple_songs = ARTIST_CACHE[artist_name]
    else:
        parameters = {
            "term": artist_name,
            "media": "music",
            "entity": "song",
            "attribute": "artistTerm",
            "country": "US",
            "limit": 200,
        }

        url = f"{SEARCH_URL}?{urlencode(parameters)}"
        request = Request(url, headers={"User-Agent": USER_AGENT})

        try:
            with urlopen(request) as response:
                data = json.loads(response.read().decode("utf-8"))
        except Exception:
            # The page can still display the local catalog if Apple is unavailable.
            data = {"results": []}

        apple_songs = data.get("results", [])
        ARTIST_CACHE[artist_name] = apple_songs

    songs_by_title = {
        normalize_title(song.get("trackName", "")): song
        for song in apple_songs
        if song.get("trackName")
    }

    results = []

    for title in song_titles:
        apple_song = songs_by_title.get(normalize_title(title), {})

        results.append({
            "id": apple_song.get("trackId") or f"{artist_name}:{title}",
            "title": title,
            "artist": artist_name,
            "preview_url": apple_song.get("previewUrl"),
            "apple_link": apple_song.get("trackViewUrl"),
            "artwork_url": apple_song.get("artworkUrl100"),
        })

    return results
