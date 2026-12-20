"""Blueprint shared by the authentication controllers (FR-01, FR-02). Owner: Mohammed Ayman.

The routes live in one controller file per functional requirement:
    fr01_register_controller.py      FR-01 register
    fr02_login_logout_controller.py  FR-02 log in / log out
"""
from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
