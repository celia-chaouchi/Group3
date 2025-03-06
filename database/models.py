from database.database import db

class Movies(db.Model):
    __tablename__ = 'movies'

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String, nullable=False)
    date = db.Column(db.Integer, nullable=True)
    tagline = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)
    minute = db.Column(db.Integer, nullable=True)
    rating = db.Column(db.Float, nullable=True)

class Actors(db.Model):
    __tablename__ = 'actors'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    name = db.Column(db.String, primary_key=True, nullable=False)
    role = db.Column(db.String, nullable=False)

class Countries(db.Model):
    __tablename__ = 'countries'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True,nullable=False)
    country = db.Column(db.String, primary_key=True,nullable=False)

class Crew(db.Model):
    __tablename__ = 'crew'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    role = db.Column(db.String, primary_key=True, nullable=False)
    name = db.Column(db.String, nullable=False)

class Genres(db.Model):
    __tablename__ = 'genres'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    genre = db.Column(db.String, primary_key=True,nullable=False)

class Languages(db.Model):
    __tablename__ = 'languages'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True,nullable=False)
    type = db.Column(db.String, nullable=False)
    language = db.Column(db.String, primary_key=True, nullable=False)

class Posters(db.Model):
    __tablename__ = 'posters'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    image_data = db.Column(db.LargeBinary, primary_key=True, nullable=True)

class Releases(db.Model):
    __tablename__ = 'releases'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    country = db.Column(db.String, db.ForeignKey('countries.country'), nullable=False)
    date = db.Column(db.Integer, db.ForeignKey('movies.date'), primary_key=True, nullable=False)
    type = db.Column(db.String, nullable=False)
    rating = db.Column(db.String, nullable=True)

class Studios(db.Model):
    __tablename__ = 'studios'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    studio = db.Column(db.String, primary_key=True, nullable=False)

class Themes(db.Model):
    __tablename__ = 'themes'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    theme = db.Column(db.String, primary_key=True, nullable=False)

class Trailers(db.Model):
    __tablename__ = 'trailers'

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), primary_key=True, nullable=False)
    video_data = db.Column(db.LargeBinary, primary_key=True, nullable=True)

class Users(db.Model):
    __tablename__ = 'users'

    username = db.Column(db.String, primary_key=True, nullable=False)
    password = db.Column(db.String, nullable=False)
