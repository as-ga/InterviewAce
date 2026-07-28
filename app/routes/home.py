from flask import render_template
from flask import Blueprint

home = Blueprint("home", __name__)


@home.get("/")
def home_page():
    return render_template("index.html")
