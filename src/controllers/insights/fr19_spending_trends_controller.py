"""FR-19 Spending trends (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/spending_trends_model.py
View:  templates/trends/fr19_spending_trends_view.html
"""
import re
from datetime import date

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from models import spending_trends_model as spending_trends

trends_bp = Blueprint("trends", __name__, url_prefix="/trends")
PERIOD = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


@trends_bp.route("/")
@login_required
def index():
    current = date.today().strftime("%Y-%m")
    month_b = request.args.get("b") or current
    month_a = request.args.get("a") or spending_trends.shift_month(month_b if PERIOD.match(month_b) else current, -1)
    error, rows, total = None, [], None
    if not (PERIOD.match(month_a) and PERIOD.match(month_b)):
        error = "Months must look like YYYY-MM."
    else:
        try:
            rows, total = spending_trends.compare_months(current_user.userId, month_a, month_b)
        except ValueError as e:
            error = str(e)
    six = spending_trends.last_six_months(current_user.userId, current)
    return render_template("trends/fr19_spending_trends_view.html", month_a=month_a, month_b=month_b, rows=rows, total=total,
                           error=error, six_labels=[p for p, _ in six], six_values=[float(v) for _, v in six])
