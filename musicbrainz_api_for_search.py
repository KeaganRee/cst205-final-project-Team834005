import requests

MUSICBRAINZ_URL = "https://musicbrainz.org/ws/2/recording"

HEADERS = {
    "User-Agent": "CST205MusicApp/1.0 (your-email@example.com)"
}


def search_music(query, limit=10):
    query = query.strip()

    if not query:
        return []

    params = {
        "query": query,
        "fmt": "json",
        "limit": limit
    }

    response = requests.get(
        MUSICBRAINZ_URL,
        params=params,
        headers=HEADERS,
        timeout=10
    )

    response.raise_for_status()

    recordings = response.json().get("recordings", [])
    results = []

    for recording in recordings:
        artists = []

        for credit in recording.get("artist-credit", []):
            if isinstance(credit, dict):
                artist = credit.get("artist", {})
                artists.append(artist.get("name", "Unknown Artist"))

        results.append({
            "title": recording.get("title", "Unknown Title"),
            "artist": ", ".join(artists),
            "id": recording.get("id"),
            "length": recording.get("length")
        })

    return results
