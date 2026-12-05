"""Personal-expense routes. Owner: Jumana (#7 to #9)."""
from flask import Blueprint

expenses_bp = Blueprint("expenses", __name__, url_prefix="/expenses")
