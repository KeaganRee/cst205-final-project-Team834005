"""
# Course: CST 205
# Title: Music Playlist Manager
# Abstract: This project allows users to create and manage playlists of their favorite songs by being able to search for songs and add them to their playlists.
# Authors: Pedro Avalos, Florencio Mendez, Kyan Lee, Alan Alvarez, and Kalyn Reed
# Date: 12/14/2026
"""

# main python file
import json
from urllib import response

# Load the artist catalog used by recommendations
from scripts.catalog import ARTIST_CATALOG, ARTISTS

# Load Apple Music preview information
from scripts.apple_music_api import get_songs_with_previews

from flask import Flask, render_template, redirect, url_for, request, session
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
import pickle
from pathlib import Path
import requests
import random
import requests
import time



sample_songs = [
    {"title": "Shape of You", "album": "÷ (Divide)", "genre": "Pop", "year": 2017},
    {"title": "Blinding Lights", "album": "After Hours", "genre": "Synth-pop", "year": 2020},
    {"title": "Rolling in the Deep", "album": "25", "genre": "Pop", "year": 2011},
    {"title": "Uptown Funk", "album": "Random Access Memories", "genre": "Funk", "year": 2013},
    {"title": "Bad Guy", "album": "When We All Fall Asleep, Where Do We Go?", "genre": "Electropop", "year": 2019},
    {"title": "God's Plan", "album": "Scorpion", "genre": "Drill", "year": 2018},
    {"title": "Single Ladies (Put a Ring on It)", "album": "I Am... Sasha Fierce", "genre": "Pop", "year": 2008},
    {"title": "Shake It Off", "album": "1989", "genre": "Pop", "year": 2014},
    {"title": "HUMBLE.", "album": "DAMN.", "genre": "Hip Hop", "year": 2017},
    {"title": "7 rings", "album": "Thank U, Next", "genre": "Pop", "year": 2018}
]

random_facts = [
    "This artist loves hiking.",
    "This artist has a pet cat.",
    "This artist enjoys photography.",
    "This artist plays video games.",
    "This artist likes cooking."
]



app = Flask(__name__)
app.config['SECRET_KEY'] = 'csumb-otter'

bootstrap = Bootstrap5(app)

# Florencio
@app.route('/songSearch')
def songSearch():
    # Getting the entered song, genre, and year
    song = request.args.get('song', '')
    genre = request.args.get('genre', '')
    year = request.args.get('year', '')

    # List of available genres
    genres = ['Pop', 'Rock', 'Hip Hop', 'Rap', 'Country', 'Jazz', 'Classical', 'Electronic', 'R&B', 'Metal', 'Reggae', 'Latin']

    # Current Year
    currentYear = datetime.now().year

    # Storing songs found
    results = []

    # Storing terms used to search
    searchTerms = []

    # Storing IDs to prevent duplication
    trackIds = []

    # Storing errors
    error = None

    # Year validation
    if year != "":
        if not year.isdecimal():
            error = "Please enter a valid year."
        elif len(year) != 4:
            error = "Please enter a four-digit year."
        elif int(year) < 1900 or int(year) > currentYear:
            error = "Please enter a year between 1900 and " + str(currentYear)

    selectedGenre = genre

    # Matching the genre with the names in iTunes
    if genre == "Hip Hop" or genre == "Rap":
        selectedGenre = "Hip-Hop/Rap"
    elif genre == "R&B":
        selectedGenre = "R&B/Soul"

    # Creating search term based on input
    if song != "":
        searchTerms = [song]
    elif genre != "" and year != "":
        searchTerms = [genre + " " + year, genre + " hits " + year, genre]
    elif genre != "":
        searchTerms = [genre, genre + " hits"]
    elif year != "":
        searchTerms = ["hits " + year, "pop " + year, "rock " + year, "hip hop " + year, "country " + year]

    # Searching the API if no validation errors
    if error == None:

        # Search using every search term
        for searchTerm in searchTerms:
            try:
                # Send a request to the iTunes API to retrieve up to 200 songs
                response = requests.get("https://itunes.apple.com/search", params={"term": searchTerm, "media": "music", "entity": "song", "country": "US", "limit": 200}, timeout=10)

                # Check if the API request was successful
                response.raise_for_status()

                # Convert the API response into Python data
                data = response.json()

                # Go through every song returned by the API
                for track in data["results"]:
                    trackId = track.get("trackId")
                    trackGenre = track.get("primaryGenreName", "")
                    trackYear = track.get("releaseDate", "")[:4]

                    matchesGenre = False
                    matchesYear = False

                    # Accept any genre if the user did not select one
                    if genre == "":
                        matchesGenre = True
                    elif selectedGenre.lower() in trackGenre.lower():
                        matchesGenre = True

                    # Accept any year if the user did not enter one
                    if year == "":
                        matchesYear = True
                    elif year == trackYear:
                        matchesYear = True

                    # Only add songs that match both filters
                    if matchesGenre and matchesYear:
                        if trackId not in trackIds:
                            trackIds.append(trackId)
                            results.append(track)

            # Display an error if the API request or data conversion fails
            except (requests.RequestException, ValueError):
                error = "Unable to retrieve songs from the API."

        # Clear the error message if at least one song was found
        if len(results) > 0:
            error = None

    # Send the search results, filters, and error message to the HTML page
    return render_template('song_search.html', song=song, genre=genre, year=year, genres=genres, currentYear=currentYear, results=results, error=error, playlists=get_playlists())

USERS_FILE = Path(app.root_path) / "users.pkl"

def load_users():
    if USERS_FILE.exists():
        with USERS_FILE.open("rb") as file:
            return pickle.load(file)

    return {}


def save_users():
    with USERS_FILE.open("wb") as file:
        pickle.dump(users, file)

users = load_users()


def search_artist(artist_name):
    url = "https://musicbrainz.org/ws/2/artist/"

    headers = {
        "User-Agent": "CST205MusicApp/1.0 (student-project)"
    }

    params = {
        "query": f'artist:"{artist_name}"',
        "fmt": "json",
        "limit": 1
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=10
    )

    print("Artist status:", response.status_code)

    if response.status_code == 503:
        time.sleep(2)

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=10
        )

        print("Artist retry status:", response.status_code)

    if response.status_code != 200:
        return None

    data = response.json()

    print("Searching for:", artist_name)
    print("Artists found:", len(data.get("artists", [])))

    if data.get("artists"):
        return data["artists"][0]

    return None

def get_artist_songs(artist_id):
    url = "https://musicbrainz.org/ws/2/recording/"

    headers = {
        "User-Agent": "CST205MusicApp/1.0 (student-project)"
    }

    params = {
        "query": f"arid:{artist_id}",
        "fmt": "json",
        "limit": 25
    }

    response = requests.get(url, headers=headers, params=params, timeout=10)
    print("Songs status:", response.status_code)

    if response.status_code != 200:
        return []

    data = response.json()


    return data.get("recordings", [])


artist_song_cache = {}

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# Alan
# Sign in and account creation page
@app.route('/signin', methods=['GET', 'POST'])
def signin():
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        action = request.form.get('action')

        if not username or not password:
            error = "Please enter a username and password."

        elif action == 'create':
            if username in users:
                error = "That username already exists."
            else:
                users[username] = {
                    "password": password,
                    "playlists": {"Favorites": []}
                }

                save_users()
                session['username'] = username
                return redirect(url_for('index'))

        elif action == 'signin':
            user = users.get(username)

            if user and user["password"] == password:
                session["username"] = username
                return redirect(url_for("index"))

            error = "Invalid username or password."

    return render_template('signin.html', error=error)


# Alan
# Sign out page
@app.route('/signout')
def signout():
    session.pop('username', None)
    session.pop('playlists', None)
    return render_template('signout.html')

# Kalyn
# Artist page to search for artists
@app.route('/artists', methods=['GET', 'POST'])
def artists():
    artist_name = None
    songs = []
    musicbrainz_songs = []
    facts = None
    if request.method == 'POST':
        artist_name = request.form.get('artist', '').strip()
        session['artist_name'] = artist_name

        facts = random.choice(random_facts)
        session['artist_fact'] = facts

        artist = search_artist(artist_name)

        if artist:
            session['artist_id'] = artist["id"]
            print("Found artist:", artist["name"])
            print("Artist ID:", artist["id"])

            time.sleep(1.1)  # Wait for a second before fetching songs
            musicbrainz_songs = get_artist_songs(artist["id"])

        if musicbrainz_songs:
            converted_songs = []

            for song in musicbrainz_songs:
                # Convert the song data to match the sample_songs format
                title = song.get("title", "Unknown Title")

                year = song.get("first-release-date", "Unknown")
                if year != "Unknown":
                    year = year[:4]

                releases = song.get("releases", [])
                if releases:
                    album = releases[0].get("title", "Unknown Album")
                else:
                    album = "Unknown Album"

                tags = song.get("tags", [])
                if tags:
                    genre = tags[0].get("name", "Unknown")
                else:
                    genre = "Unknown"

                converted_songs.append({
                    "title": title,
                    "album": album,
                    "genre": genre,
                    "year": year
                })
            artist_song_cache[artist["id"]] = converted_songs
            if len(converted_songs) >= 5:
                songs = random.sample(converted_songs, 5)
            else:
                songs = converted_songs
        else:
            print("MusicBrainz unavailable, using sample songs.")
            songs = random.sample(sample_songs, 5)

    return render_template('artists.html', artist_name=artist_name, songs=songs, facts=facts)


# Kalyn
# Shuffle artist songs
@app.route('/artists/shuffle', methods=['POST'])
def shuffle_artist():
    artist_name = session.get('artist_name')
    artist_id = session.get('artist_id')

    facts = session.get('artist_fact')
    songs = []

    if artist_id in artist_song_cache:
        song_pool = artist_song_cache[artist_id]

        if len(song_pool) >= 5:
            songs = random.sample(song_pool, 5)
        else:
            songs = song_pool

    return render_template(
        'artists.html',
        artist_name=artist_name,
        songs=songs,
        facts=facts
    )

# Alan
# This was the old search page that isn't used anymore
@app.route('/search')
def search():
    return render_template('search.html')

# Kyan
# Randomly display artist recommendations
@app.route('/recommendation')
def recommendation():
    selected_artists = random.sample(ARTISTS, min(5, len(ARTISTS)))

    recommendations = []

    for artist_name in selected_artists:
        songs = get_songs_with_previews(
            artist_name,
            ARTIST_CATALOG[artist_name]
        )

        recommendations.append({"name": artist_name,"songs": songs})

    return render_template(
        "recommendation.html",
        recommendations=recommendations,
        playlists=get_playlists()
    )

# Pedro
# Load the user's playlists from the session or database
def get_playlists():
    username = session.get("username")
    if username in users:
        user = users[username]
        if "playlists" not in user:
            user["playlists"] = {"Favorites": session.get("playlist", [])}
            save_users()
        return user["playlists"]

    playlists = session.get("playlists")
    if playlists is None:
        playlists = {"Favorites": session.get("playlist", [])}
        session["playlists"] = playlists
    return playlists

# Pedro
# Save the user's playlists to the session or database
def save_playlists(playlists):
    username = session.get("username")
    if username in users:
        users[username]["playlists"] = playlists
        save_users()
    session["playlists"] = playlists


# Pedro
# Choose a playlist name from the request or default to "Favorites"
def selected_playlist_name():
    playlists = get_playlists()
    requested = request.args.get("name") or request.form.get("playlist_name")
    return requested if requested in playlists else next(iter(playlists), "Favorites")

# Pedro
# Displays the user's playlists and saved songs
@app.route('/playlist')
def playlist():
    playlists = get_playlists()
    selected_name = selected_playlist_name()
    return render_template(
        "playlist.html",
        playlists=playlists,
        selected_name=selected_name,
        playlist=playlists.get(selected_name, [])
    )

# Pedro
# Create a new playlist
@app.route("/playlist/create", methods=["POST"])
def create_playlist():
    name = request.form.get("name", "").strip()
    if name:
        playlists = get_playlists()
        playlists.setdefault(name, [])
        save_playlists(playlists)
        return redirect(url_for("playlist", name=name))
    return redirect(url_for("playlist"))


# Pedro
# Delete a playlist
@app.route("/playlist/delete", methods=["POST"])
def delete_playlist():
    name = request.form.get("playlist_name", "").strip()
    playlists = get_playlists()

    if name in playlists and name != "Favorites":
        del playlists[name]

    if not playlists:
        playlists["Favorites"] = []

    save_playlists(playlists)
    return redirect(url_for("playlist"))


# Pedro
# Add a song to a playlist
@app.route("/api/playlist", methods=["POST"])
def add_to_playlist():
    track = request.get_json(silent=True) or request.form.to_dict()
    playlist_name = track.get("playlist_name") or request.form.get("playlist_name")

    if not track.get("id") or not playlist_name:
        return redirect(url_for("playlist")) if request.form else (jsonify({"error": "Song and playlist are required"}), 400)

    playlists = get_playlists()
    if playlist_name not in playlists:
        return redirect(url_for("playlist")) if request.form else (jsonify({"error": "Playlist not found"}), 404)

    playlist = playlists[playlist_name]
    if not any(str(song["id"]) == str(track["id"]) for song in playlist):
        playlist.append({
            "id": track["id"],
            "title": track.get("title", "Unknown title"),
            "artist": track.get("artist", "Unknown artist"),
            "album": track.get("album", ""),
            "artwork_url": track.get("artwork_url", ""),
            "preview_url": track.get("preview_url", "")
        })

    save_playlists(playlists)

    response = {
        "message": "Song added",
        "playlist": playlist,
        "playlist_name": playlist_name
    }
    return redirect(url_for("playlist", name=playlist_name)) if request.form else jsonify(response)

# Pedro
# Remove a song from a playlist
@app.route("/playlist/<track_id>/remove", methods=["POST"], endpoint="remove_from_playlist_form")
@app.route("/api/playlist/<track_id>", methods=["DELETE"], endpoint="remove_from_playlist_api")
def remove_from_playlist(track_id):
    playlists = get_playlists()
    playlist_name = selected_playlist_name()
    playlist = playlists[playlist_name]
    playlist = [
        song for song in playlist
        if str(song["id"]) != str(track_id)
    ]

    playlists[playlist_name] = playlist
    save_playlists(playlists)

    response = {
        "message": "Song removed",
        "playlist": playlist,
        "playlist_name": playlist_name
    }
    return redirect(url_for("playlist", name=playlist_name)) if request.form else jsonify(response)


# Pedro
# Removes every song from a playlist
@app.route("/playlist/clear", methods=["POST"], endpoint="clear_playlist_form")
@app.route("/api/playlist", methods=["DELETE"], endpoint="clear_playlist_api")
def clear_playlist():
    playlists = get_playlists()
    playlist_name = selected_playlist_name()
    playlists[playlist_name] = []
    save_playlists(playlists)

    response = {
        "message": "Playlist cleared",
        "playlist": []
    }
    return redirect(url_for("playlist", name=playlist_name)) if request.form else jsonify(response)



if __name__ == "__main__":
    app.run(debug=True)
