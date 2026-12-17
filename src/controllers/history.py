"""Expense history with search and filters (FR-06, FR-08). Owner: Mohammed Ayman."""
import calendar
from datetime import date

from flask import Blueprint, current_app, render_template, request
from flask_login import current_user, login_required

from extensions import db
from forms.filter_form import FilterForm
from models import expense_query

history_bp = Blueprint("history", __name__, url_prefix="/expenses")


@history_bp.route("/")
@login_required
def index():
    form = FilterForm(request.args)
    filters = {}
    filtering = False
    if form.is_active():
        if form.validate():
            filters, filtering = form.filters(), True
        # invalid ranges: errors are shown and the normal history is listed

    if filtering:
        query = expense_query.search(current_user.userId, **filters)
    else:
        query = expense_query.history_for(current_user.userId)
    count, total = expense_query.count_and_total(current_user.userId, **filters)

    page = request.args.get("page", 1, type=int)
    pagination = db.paginate(query, page=page, per_page=current_app.config["EXPENSES_PER_PAGE"], error_out=False)

    # keep the filters in the page links
    args = {k: v for k, v in request.args.to_dict(flat=False).items() if k != "page"}
    return render_template("expenses/history.html", form=form, pagination=pagination, filtering=filtering,
                           count=count, total=total, link_args=args)


@history_bp.app_template_global()
def expense_summary():
    """Dashboard card data: this month's total and the 5 newest expenses."""
    today = date.today()
    first = today.replace(day=1)
    last = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    return {
        "month_total": expense_query.month_total(current_user.userId, first, last),
        "recent": db.session.scalars(expense_query.history_for(current_user.userId).limit(5)).all(),
    }
