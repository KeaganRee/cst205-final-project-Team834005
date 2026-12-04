#main python file
import json


from flask import Flask, render_template, redirect, url_for, request, session
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
import pickle
from pathlib import Path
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


def search_artist(artist_name):
    url = "https://musicbrainz.org/ws/2/artist/"

    headers = {
        "User-Agent": "CST205MusicApp/1.0 (student-project)"
    }

    params = {
        "query": f"artist:{artist_name}",
        "fmt": "json",
        "limit": 1
    }

    response = requests.get(url, headers=headers, params=params)

    data = response.json()

    print("Artist status:", response.status_code)
   


    if "artists" in data and data["artists"]:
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

    response = requests.get(url, headers=headers, params=params)

    data = response.json()

    print("Songs status:", response.status_code)
    if "recordings" not in data:
        return []
    return data ["recordings"]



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
                    "password": password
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
    return render_template('signout.html')

@app.route('/artists', methods=['GET', 'POST'])
def artists():
    artist_name = None
    songs = []
    musicbrainz_songs = []
    if request.method == 'POST':
        artist_name = request.form.get('artist', '').strip()
        session['artist_name'] = artist_name

        artist = search_artist(artist_name)

        if artist:
            session['artist_id'] = artist["id"]
            print("Found artist:", artist["name"])
            print("Artist ID:", artist["id"])

            time.sleep(1)  # Wait for a second before fetching songs
            musicbrainz_songs = get_artist_songs(artist["id"])

        if musicbrainz_songs:
                print("Songs received:", len(musicbrainz_songs))
        else:
            print("MusicBrainz unavailable, using sample songs.")
            songs = random.sample(sample_songs, 5)

    return render_template('artists.html', artist_name=artist_name, songs=songs)



@app.route('/artists/shuffle', methods=['POST'])
def shuffle_artist():
    artist_name = session.get('artist_name')
    songs = random.sample(sample_songs, 5)

    return render_template(
        'artists.html',
        artist_name=artist_name,
        songs=songs
    )

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/recommendation')
def recommendation():
    return render_template('recommendation.html')

@app.route('/playlist')
def playlist():
    return render_template('playlist.html')





if __name__ == "__main__":
    app.run(debug=True)
