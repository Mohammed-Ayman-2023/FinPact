"""FR-06 Expense history (CONTROLLER). Owner: Mohammed Ayman.

Model: repositories/expense_repository.py (history_page, count_and_total), models/personal_expense_model.py
View:  templates/expenses/fr06_expense_history_view.html
The page also applies the FR-08 search and filters.
"""
from flask import Blueprint, current_app, render_template, request
from flask_login import current_user, login_required

from controllers.expenses.fr08_search_filter_controller import read_filters
from repositories import ExpenseRepository

history_bp = Blueprint("history", __name__, url_prefix="/expenses")


@history_bp.route("/")
@login_required
def index():
    form, filters, filtering = read_filters(request.args)  # FR-08

    expenses = ExpenseRepository()
    count, total = expenses.count_and_total(current_user.userId, **filters)

    page = request.args.get("page", 1, type=int)
    pagination = expenses.history_page(current_user.userId, page, current_app.config["EXPENSES_PER_PAGE"], **filters)

    # keep the filters in the page links
    args = {k: v for k, v in request.args.to_dict(flat=False).items() if k != "page"}
    return render_template("expenses/fr06_expense_history_view.html", form=form, pagination=pagination, filtering=filtering,
                           count=count, total=total, link_args=args)
