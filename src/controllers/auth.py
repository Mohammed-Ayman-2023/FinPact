"""Authentication routes. Owner: Mohammed (#4 and #5)."""
from flask import Blueprint, render_template

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.get("/login")
def login():
    return render_template("auth/login.html")


@auth_bp.get("/register")
def register():
    return render_template("auth/register.html")
