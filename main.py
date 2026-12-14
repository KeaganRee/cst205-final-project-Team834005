#main python file
from flask import Flask, render_template, redirect, url_for, request, session
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime
import pickle
from pathlib import Path
import requests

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
    return render_template('song_search.html', song=song, genre=genre, year=year, genres=genres, currentYear=currentYear, results=results, error=error)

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