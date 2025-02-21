from flask import Flask
app = Flask(__name__)

@app.route("/home")
def hello():
    return "Hello, World! I am running on a container!"

@app.route("/login")
def hello():
    return "Hello, World! I am running on a container!"

@app.route("/login/administrateur/<int: id_administrateur>")
def hello():
    return "Hello, World! I am running on a container!"

if __name__ == "__main__":
    app.run()