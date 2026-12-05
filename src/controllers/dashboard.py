"""Dashboard routes. Owner: Mohammed."""
from flask import Blueprint, redirect, render_template, url_for

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/")
def home():
    return redirect(url_for("dashboard.index"))


@dashboard_bp.get("/dashboard")
def index():
    return render_template("dashboard/index.html")
