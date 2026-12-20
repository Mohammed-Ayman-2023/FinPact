
"""Dashboard (CONTROLLER): the landing page after login. Owner: Mohammed Ayman.

It brings together FR-03 (recent expenses), FR-12 (balances), FR-16 (budget usage), FR-17 (warnings),
FR-18 and FR-19 (charts). View: templates/dashboard/dashboard_view.html
"""

import calendar
from datetime import date

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from models import balances_model as balances
from repositories import ExpenseRepository, NotificationRepository, SharedExpenseRepository
from models.budget_monitor_model import BudgetMonitor
from models.spending_analytics_model import by_category
from models.spending_trends_model import last_six_months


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

    expenses = ExpenseRepository()
    month_total = expenses.count_and_total(current_user.userId, date_from=first, date_to=last)[1]
    recent = expenses.recent(current_user.userId, limit=5)

    you_owe, you_are_owed = balances.user_totals(
        current_user.userId
    )

    open_bills = [
        bill
        for bill in SharedExpenseRepository().for_user(current_user.userId)
        if balances.status(bill) == "Open"
    ]

    # FR-16: Current month's budget summary.
    current_period = today.strftime("%Y-%m")

    budget_usage = BudgetMonitor.usage(
        current_user.userId,
        current_period
    )

    # FR-17: Unread budget notifications.
    unread_notifications = NotificationRepository().unread_count(
        current_user.userId
    )

    # Dashboard charts (reuse FR-18 analytics and FR-19 trends): this month by category, last six months.
    _, category_rows = by_category(current_user.userId, first, last)
    chart_categories = [{"label": r["category"], "total": float(r["total"])} for r in category_rows]
    chart_trend = [{"label": period, "total": float(total)}
                   for period, total in last_six_months(current_user.userId, current_period)]

    return render_template(
        "dashboard/dashboard_view.html",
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
