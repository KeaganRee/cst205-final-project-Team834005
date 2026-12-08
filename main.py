#main python file
from flask import Flask, render_template, request
from datetime import datetime
app = Flask(__name__)
@app.route('/')
def home():
    return 'YO'

@app.route('/songSearch')
def songSearch():
    song = request.args.get('song', '')
    genre = request.args.get('genre', '')
    year = request.args.get('year', '')
    genres = [
        'Pop',
        'Rock',
        'Hip Hop',
        'Rap',
        'Country',
        'Jazz',
        'Classical',
        'Electronic',
        'R&B',
        'Metal',
        'Reggae',
        'Latin'
    ]

    currentYear = datetime.now().year

    return render_template('song_search.html', song=song, genre=genre, year=year, genres=genres, currentYear=currentYear)
from flask import Flask, render_template, redirect, url_for, request, session
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
import pickle
from pathlib import Path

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

@app.route('/artists')
def artists():
    return render_template('artists.html')

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/recommendation')
def recommendation():
    return render_template('recommendation.html')

@app.route('/playlist')
def playlist():
    return render_template('playlist.html')
