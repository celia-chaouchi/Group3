import flask
from flask import Flask
app = Flask(__name__)

@app.route("/home")
def home():
    return flask.render_template("show_home.html.jinja2")

@app.route("/login")
def login():
    return flask.render_template("show_login.html.jinja2")

@app.route("/login/administrateur/<int: id_administrateur>")
def hello():
    return "Hello, World! I am running on a container!"

if __name__ == "__main__":
    app.run()