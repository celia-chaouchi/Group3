import flask
from flask import Flask, session, flash, render_template, redirect, url_for, request
from functools import wraps

app = Flask(__name__)

app.secret_key = "super secret key"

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

@app.route("/welcome")
def welcome():
    return flask.render_template("show_welcome.html.jinja2")

@app.route("/login", methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['user_id'] != 'admin' or request.form['password'] != 'admin':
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

@app.route("/hello")
def hello():
    return "Hello, World! I am running on a container!"


if __name__ == "__main__":
    app.run()
