"""FR-18 Spending analytics (CONTROLLER). Owner: Mohammed Ayman.

Model: models/spending_analytics_model.py
View:  templates/analytics/fr18_spending_analytics_view.html
"""
from datetime import date

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from models import spending_analytics_model as spending_analytics

analytics_bp = Blueprint("analytics", __name__, url_prefix="/analytics")


def _parse(value):
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


@analytics_bp.route("/")
@login_required
def index():
    """A month (default: current) or a custom range of up to 12 months."""
    error = None
    today = date.today()
    month = request.args.get("month") or today.strftime("%Y-%m")
    date_from, date_to = _parse(request.args.get("from")), _parse(request.args.get("to"))
    if date_from or date_to:
        if not (date_from and date_to):
            error = "Choose both a start and an end date."
        elif date_from > date_to:
            error = "'From' must not be after 'To'."
        elif (date_to.year - date_from.year) * 12 + (date_to.month - date_from.month) >= 12:
            error = "A custom period can be at most 12 months."
        label = f"{date_from} to {date_to}" if not error else ""
    if error or not (date_from or date_to):
        try:
            year, mon = (int(x) for x in month.split("-"))
            date_from = date(year, mon, 1)
        except ValueError:
            date_from, month = today.replace(day=1), today.strftime("%Y-%m")
        nxt = date(date_from.year + (date_from.month == 12), date_from.month % 12 + 1, 1)
        date_to = date.fromordinal(nxt.toordinal() - 1)
        label = date_from.strftime("%B %Y")
    total, rows = spending_analytics.by_category(current_user.userId, date_from, date_to)
    return render_template("analytics/fr18_spending_analytics_view.html", rows=rows, total=total, label=label, error=error, month=month,
                           date_from=request.args.get("from", ""), date_to=request.args.get("to", ""),
                           labels=[r["category"] for r in rows], values=[float(r["total"]) for r in rows])
