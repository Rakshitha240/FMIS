"""Basic routes used to confirm that the application is running."""

from flask import Blueprint, render_template

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    """Render the home page."""
    return render_template("home.html")
