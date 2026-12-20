
"""DashboardController (landing page after login)."""

import calendar
from datetime import date

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from models import balances, expense_query
from models.shared_expense import SharedExpense
from models.budget_monitor import BudgetMonitor
from models.budget_notification import BudgetNotification
from models.spending_analytics import by_category
from models.spending_trends import last_six_months


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def home():
    return redirect(url_for("dashboard.index"))


@dashboard_bp.route("/dashboard")
@login_required
def index():
    today = date.today()
    first = today.replace(day=1)
    last = today.replace(
        day=calendar.monthrange(today.year, today.month)[1]
    )

    month_total = expense_query.month_total(
        current_user.userId, first, last
    )

    recent = db.session.scalars(
        expense_query.history_for(current_user.userId).limit(5)
    ).all()

    you_owe, you_are_owed = balances.user_totals(
        current_user.userId
    )

    open_bills = [
        bill
        for bill in SharedExpense.for_user(current_user.userId)
        if balances.status(bill) == "Open"
    ]

    # FR-16: Current month's budget summary.
    current_period = today.strftime("%Y-%m")

    budget_usage = BudgetMonitor.usage(
        current_user.userId,
        current_period
    )

    # FR-17: Unread budget notifications.
    unread_notifications = BudgetNotification.unread_count(
        current_user.userId
    )

    # Dashboard charts (reuse FR-18 analytics and FR-19 trends): this month by category, last six months.
    _, category_rows = by_category(current_user.userId, first, last)
    chart_categories = [{"label": r["category"], "total": float(r["total"])} for r in category_rows]
    chart_trend = [{"label": period, "total": float(total)}
                   for period, total in last_six_months(current_user.userId, current_period)]

    return render_template(
        "dashboard/index.html",
        chart_categories=chart_categories,
        chart_trend=chart_trend,
        month_total=month_total,
        month_name=today.strftime("%B %Y"),
        recent=recent,
        you_owe=you_owe,
        you_are_owed=you_are_owed,
        open_bills=open_bills[:5],
        budget_usage=budget_usage,
        unread_notifications=unread_notifications
    )
