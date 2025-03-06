import flask
from flask import Flask, session, flash, render_template, redirect, url_for, request, send_file, jsonify, send_from_directory
import os
from functools import wraps
from database.database import db, Users
import io

app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))  
DB_PATH = os.path.join(BASE_DIR, "database", "sqlite_N=100_seed=42.db")

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = "super secret key"
db.init_app(app)
with app.test_request_context():
    from database.models import Movies, Posters, Genres, Actors, Countries, Crew, Languages, Releases, Studios, Themes, Trailers, Users



def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'logged_in' in session:
            return f(*args, **kwargs)
        else:
            flash('You need to login first.')
            return redirect(url_for('login'))

    return wrap


@app.route("/home")
def home():
    return flask.render_template("show_home.html.jinja2")

@app.route("/")
def index():
    return redirect(url_for('welcome'))

@app.route("/welcome")
def welcome():
    return flask.render_template("show_welcome.html.jinja2")


@app.route("/login", methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['user_id'] == 'admin' and request.form['password'] == 'admin':
            session['logged_in'] = True
            flash('Welcome Admin')
            return redirect(url_for('admin'))
        elif request.form['user_id'] not in Users:
            error = 'Invalid Credentials. Please try again.'
        elif Users[request.form['user_id']] != request.form['password']:
            error = 'Invalid Credentials. Please try again.'
        else:
            session['logged_in'] = True
            flash('You were just logged in')
            return redirect(url_for('home'))
    return flask.render_template('show_login.html.jinja2', error=error)


@app.route("/logout")
@login_required
def logout():
    session.pop('logged_in', None)
    flash('You were just logged out')
    return redirect(url_for('welcome'))

@app.route("/register", methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        if request.form['user_id'] in Users:
            error = 'User already exists'
        else:
            Users[request.form['user_id']] = request.form['password']
            flash('You were successfully registered')
            return redirect(url_for('login'))
    return flask.render_template('show_register.html.jinja2', error=error)

@app.route("/test")
def test():
    return flask.render_template("index.html.jinja2")

@app.route("/image/<int:movie_id>")
def get_poster(movie_id):
    poster = Posters.query.filter_by(movie_id=movie_id).first()
    if poster is not None:
        image = io.BytesIO(poster.image_data)
        return send_file(image, mimetype='image/jpeg')
    else:
        return send_from_directory("static", "blank.jpg")

@app.route("/title/<int:movie_id>")
def get_title(movie_id):
    movie = Movies.query.filter_by(id=movie_id).first()
    return movie.name

@app.route("/new_releases")
def get_new_releases():
    new_releases = Movies.query.order_by(Movies.date.desc()).limit(10).all()
    nr_list = []
    for nr in new_releases:
        print(nr.id)
        poster_url = url_for('get_poster', movie_id=nr.id)
        nr_list.append({"id": nr.id, "name": nr.name, "date": nr.date, "rating": nr.rating, "desc": nr.description, "poster_url": poster_url})
    return jsonify(nr_list)
@app.route("/rating")
def get_ratings():
    ratings = Movies.query.order_by(Movies.rating.desc()).limit(10).all()
    rg_list = []
    for rg in ratings:
        print(rg.id)
        poster_url = url_for('get_poster', movie_id=rg.id)
        rg_list.append({"id": rg.id, "name": rg.name, "date": rg.date, "rating": rg.rating, "desc": rg.description, "poster_url": poster_url})
    return jsonify(rg_list)
@app.route("/random_poster")
def get_random_poster():
    poster = Posters.query.order_by(db.func.random()).first()
    image = io.BytesIO(poster.image_data)
    return send_file(image, mimetype='image/jpeg')

@app.route("/movie/<int:movie_id>")
def get_movie(movie_id):
    movie = Movies.query.filter_by(id=movie_id).first()
    genres = Genres.query.filter_by(movie_id=movie_id).all()
    actors = Actors.query.filter_by(movie_id=movie_id).all()
    crew = Crew.query.filter_by(movie_id=movie_id).all()
    languages = Languages.query.filter_by(movie_id=movie_id).all()
    studios = Studios.query.filter_by(movie_id=movie_id).all()
    countries = Countries.query.filter_by(movie_id=movie_id).all()
    themes = Themes.query.filter_by(movie_id=movie_id).all()
    releases = Releases.query.filter_by(movie_id=movie_id).all()
    country_list = [country.country for country in countries]
    theme_list = [theme.theme for theme in themes]
    release_list = [{"country": release.country, "date": release.date, "type": release.type, "rating": release.rating} for release in releases]
    studio_list = [studio.studio for studio in studios]
    language_list = [{"type": lang.type, "language": lang.language} for lang in languages]
    crew_list = [{"role": c.role, "name": c.name} for c in crew]
    genre_list = [genre.genre for genre in genres]
    actor_list = [{"name": actor.name, "role": actor.role} for actor in actors]
    return flask.render_template("movie.html.jinja2", releases=release_list, themes=theme_list, countries=country_list, languages=language_list, studio=studio_list, crew = crew_list, genres=genre_list, actors=actor_list,movie=movie, movie_id=movie_id, title=movie.name, date=movie.date, desc=movie.description, rating=movie.rating)


@app.route("/list_movies")
def get_movies():
    query = Movies.query

    # Récupération des paramètres GET
    release_year = request.args.get("release_year", type=int)
    release_type = request.args.get("release_type", type=str)
    rating = request.args.get("rating", type=float)
    duration = request.args.get("duration", type=int)
    genre = request.args.get("genre", type=str)
    country = request.args.get("country", type=str)
    studio = request.args.get("studio", type=str)
    director = request.args.get("director", type=str)
    crew_name = request.args.get("crew_name", type=str)
    crew_role = request.args.get("crew_role", type=str)
    actor = request.args.get("actor", type=str)
    role = request.args.get("role", type=str)
    language = request.args.get("language", type=str)
    theme = request.args.get("theme", type=str)

    # Appliquer les filtres dynamiquement
    if release_year:
        query = query.filter(Movies.date == release_year)
    if rating:
        query = query.filter(Movies.rating >= rating)
    if duration:
        query = query.filter(Movies.minute >= duration)

    if genre:
        query = query.join(Genres).filter(Genres.genre == genre)
    if country:
        query = query.join(Countries).filter(Countries.country == country)
    if studio:
        query = query.join(Studios).filter(Studios.studio == studio)
    if director:
        query = query.join(Crew).filter(Crew.role == "Director", Crew.name == director)
    if crew_name:
        query = query.join(Crew).filter(Crew.name == crew_name)
    if crew_role:
        query = query.join(Crew).filter(Crew.role == crew_role)
    if actor:
        query = query.join(Actors).filter(Actors.name == actor)
    if role:
        query = query.join(Actors).filter(Actors.role == role)
    if language:
        query = query.join(Languages).filter(Languages.language == language)
    if theme:
        query = query.join(Themes).filter(Themes.theme == theme)

    # Récupérer les films filtrés
    movies = query.all()

    movie_list = []
    for movie in movies:
        poster_url = url_for('get_poster', movie_id=movie.id)
        movie_list.append({
            "id": movie.id, "name": movie.name, "date": movie.date,
            "rating": movie.rating, "desc": movie.description,
            "poster_url": poster_url
        })

    return jsonify(movie_list)

@app.route("/movies")
def movies():
    return flask.render_template("list.html.jinja2")

if __name__ == "__main__":
    app.run()
