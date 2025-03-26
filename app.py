import flask
from flask import Flask, session, flash, render_template, redirect, url_for, request, send_file, jsonify, send_from_directory
import os
import sqlite3
from functools import wraps
from database.database import db
import io
from sqlalchemy import inspect
from datetime import date
from sqlalchemy.sql import func

app = Flask(__name__)
DATABASE = "sqlite_N=100_seed=42.db"
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "sqlite_N=10000_seed=42.db")

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = "super_secret_key"
db.init_app(app)
with app.test_request_context():
    from database.models import Movies, Posters, Genres, Actors, Countries, Crew, Languages, Releases, Studios, Themes, Trailers, Users
    inspector = inspect(db.engine)
    if not inspector.has_table('users'):
        Users.__table__.create(db.engine)
        print("Table Users créée.")
    else:
        print("La table Users existe déjà.")


def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'logged_in' in session:
            return f(*args, **kwargs)
        else:
            flash('You need to login first.')
            return redirect(url_for('login'))

    return wrap

def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' in session and session["user_id"]=="admin":
            return f(*args, **kwargs)
        else:
            flash('You need to login as admin first.')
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
    return flask.render_template("index.html.jinja2")

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Vérifier si l'utilisateur existe déjà
        existing_user = Users.query.filter_by(username=username).first()
        if existing_user:
            return "Erreur : Ce nom d'utilisateur existe déjà."

        # Créer un nouvel utilisateur
        new_user = Users(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("show_register.html.jinja2")



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Requête avec SQLAlchemy pour vérifier l'utilisateur
        user = Users.query.filter_by(username=username, password=password).first()

        if user:
            session["user_id"] = user.username  # Ici, on utilise le username comme identifiant
            return redirect(url_for("home"))
        elif username=="admin" and password=="admin":
            session["user_id"] = "admin"
            print("admin", session)
            return redirect(url_for("admin"))
        else:
            return render_template("show_login.html.jinja2", error="Nom d'utilisateur ou mot de passe incorrect.")
    return render_template("show_login.html.jinja2")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))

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
    current_year = date.today().year
    new_releases = Movies.query.filter(Movies.date <= current_year).order_by(Movies.date.desc()).limit(10).all()
    nr_list = []
    for nr in new_releases:
        poster_url = url_for('get_poster', movie_id=nr.id)
        nr_list.append({"id": nr.id, "name": nr.name, "date": nr.date, "rating": nr.rating, "desc": nr.description, "poster_url": poster_url})
    return jsonify(nr_list)

@app.route("/action")
def get_action():
    action = Genres.query.filter_by(genre="Action").limit(10).all()
    action_list = []
    for genre in action:
        movie = Movies.query.get(genre.movie_id)
        if movie:
            poster_url = url_for('get_poster', movie_id=movie.id)
            action_list.append({"id": movie.id, "name": movie.name, "date": movie.date, "rating": movie.rating, "desc": movie.description, "poster_url": poster_url})
    return jsonify(action_list)

@app.route("/rating")
def get_ratings():
    ratings = Movies.query.order_by(Movies.rating.desc()).limit(10).all()
    rg_list = []
    for rg in ratings:
        print(rg.id)
        poster_url = url_for('get_poster', movie_id=rg.id)
        rg_list.append({"id": rg.id, "name": rg.name, "date": rg.date, "rating": rg.rating, "desc": rg.description, "poster_url": poster_url})
    return jsonify(rg_list)
@app.route("/random_movie")
def get_random_movie():
    random_movie = Movies.query.order_by(func.random()).first()
    poster_url = url_for('get_poster', movie_id=random_movie.id)
    return jsonify({"id": random_movie.id, "name": random_movie.name, "date": random_movie.date, "rating": random_movie.rating, "desc": random_movie.description, "poster_url": poster_url})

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
def list_movies():
    # Nombre de films par page
    per_page = request.args.get('per_page', 50, type=int)
    page = request.args.get('page', 1, type=int)

    # Préparation de la requête de base
    query = Movies.query

    # Filtres (identique à votre implémentation précédente)
    release_year = request.args.get("release_year", type=int)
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

    # Application des filtres (identique à votre implémentation précédente)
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

    # Pagination
    total_movies = query.count()
    total_pages = (total_movies + per_page - 1) // per_page

    movies = (query.order_by(Movies.id)
              .offset((page - 1) * per_page)
              .limit(per_page)
              .all())

    movie_list = []
    for movie in movies:
        poster_url = url_for('get_poster', movie_id=movie.id)
        movie_list.append({
            "id": movie.id,
            "name": movie.name,
            "date": movie.date,
            "rating": movie.rating,
            "desc": movie.description,
            "poster_url": poster_url
        })

    return jsonify({
        "movies": movie_list,
        "current_page": page,
        "pages": total_pages,
        "total_movies": total_movies
    })

@app.route("/movie/<int:movie_id>", methods=["GET", "POST"])
def movie_detail(movie_id):
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST" and "user_id" in session:
        rating = request.form["rating"]
        comment = request.form["comment"]
        user_id = session["user_id"]

        cursor.execute(
            "INSERT INTO reviews (user_id, movie_id, rating, comment) VALUES (?, ?, ?, ?)",
            (user_id, movie_id, rating, comment),
        )
        conn.commit()

    cursor.execute("SELECT name, desc FROM movies WHERE id = ?", (movie_id,))
    movie = cursor.fetchone()

    cursor.execute(
        "SELECT users.username, rating, comment FROM reviews JOIN users ON reviews.user_id = users.id WHERE movie_id = ?",
        (movie_id,),
    )
    reviews = cursor.fetchall()

    return render_template("movie.html.jinja2", movie=movie, reviews=reviews)

@app.route("/admin")
@admin_required
def admin():
    movies = Movies.query.all()
    return render_template("admin.html.jinja2", movies=movies)

@app.route("/add_movie", methods=["GET", "POST"])
@admin_required
def add_movie():
    if request.method == "POST":
        id = request.form["id"]
        name = request.form["name"]
        date = request.form["date"]
        tagline = request.form["tagline"]
        rating = request.form["rating"]
        minute = request.form["minute"]
        description = request.form["description"]

        new_movie = Movies(id=id, name=name, date=date, rating=rating, description=description, tagline=tagline, minute=minute)
        db.session.add(new_movie)
        db.session.commit()
        return redirect(url_for("admin"))

    return render_template("add_movie.html.jinja2")

@app.route("/edit_movie/<int:movie_id>", methods=["GET", "POST"])
@admin_required
def edit_movie(movie_id):
    movie = Movies.query.filter_by(id=movie_id).first()

    if request.method == "POST":
        movie.name = request.form["name"]
        movie.date = request.form["date"]
        movie.tagline = request.form["tagline"]
        movie.rating = request.form["rating"]
        movie.minute = request.form["minute"]
        movie.description = request.form["description"]

        db.session.commit()
        return redirect(url_for("admin"))

    return render_template("edit_movie.html.jinja2", movie=movie)

@app.route("/delete_movie/<int:movie_id>")
@admin_required
def delete_movie(movie_id):
    movie = Movies.query.filter_by(id=movie_id).first()
    db.session.delete(movie)
    db.session.commit()
    return redirect(url_for("admin"))

@app.route("/movies")
def movies():
    return flask.render_template("list.html.jinja2")

if __name__ == "__main__":
    app.run()
