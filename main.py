#main python file
from flask import Flask, jsonify, render_template, redirect, url_for, request, session
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
import pickle
from pathlib import Path
import random

from scripts.catalog import ARTIST_CATALOG, ARTISTS
from scripts.apple_music_api import get_songs_with_previews

app = Flask(__name__)
app.config['SECRET_KEY'] = 'csumb-otter'

bootstrap = Bootstrap5(app)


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


@app.route('/')
def index():
    return render_template('index.html')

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

@app.route('/signout')
def signout():
    session.pop('username', None)
    session.pop('playlists', None)
    return render_template('signout.html')

@app.route('/artists')
def artists():
    return render_template('artists.html')

@app.route('/search')
def search():
    return render_template('search.html')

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


def save_playlists(playlists):
    username = session.get("username")
    if username in users:
        users[username]["playlists"] = playlists
        save_users()
    session["playlists"] = playlists


def selected_playlist_name():
    playlists = get_playlists()
    requested = request.args.get("name") or request.form.get("playlist_name")
    return requested if requested in playlists else next(iter(playlists), "Favorites")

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


@app.route("/playlist/create", methods=["POST"])
def create_playlist():
    name = request.form.get("name", "").strip()
    if name:
        playlists = get_playlists()
        playlists.setdefault(name, [])
        save_playlists(playlists)
        return redirect(url_for("playlist", name=name))
    return redirect(url_for("playlist"))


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
