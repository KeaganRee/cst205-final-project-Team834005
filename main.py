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