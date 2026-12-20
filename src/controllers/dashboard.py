"""Dashboard (landing page after login). Owner: Mohammed Ayman.

The page is built from small cards. Each feature adds its own card template in
templates/dashboard/ and its data through a template global registered by its own
Blueprint, so no one has to edit this file:
    _spending.html          Mohammed (history Blueprint, FR-06)
    _shared_balances.html   Haneen   (shared_expenses Blueprint, FR-12)
    _budget.html            Jumana   (budgets Blueprint, FR-16)
    _notifications.html     Jumana   (notifications Blueprint, FR-17)
"""
from datetime import date

from flask import Blueprint, redirect, render_template, url_for
from flask_login import login_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def home():
    return redirect(url_for("dashboard.index"))


@dashboard_bp.route("/dashboard")
@login_required
def index():
    return render_template("dashboard/index.html", month_name=date.today().strftime("%B %Y"))
