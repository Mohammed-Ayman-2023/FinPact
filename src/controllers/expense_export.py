
"""CSV export for personal expenses (FR-22)."""

import csv
from datetime import date
from io import StringIO

from flask import Blueprint, Response, abort, request
from flask_login import current_user, login_required
from sqlalchemy import select

from extensions import db
from forms.filter_form import FilterForm
from models import expense_query


expense_export_bp = Blueprint("expense_export", __name__)


def safe_csv_value(value):
    """Prevent spreadsheet formula injection."""
    value = "" if value is None else str(value)

    if value.startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


@expense_export_bp.route("/expenses/export.csv", methods=["GET"])
@login_required
def export_personal_expenses():
    form = FilterForm(request.args)

    if form.is_active():
        if not form.validate():
            abort(400)

        filters = form.filters()
        query = expense_query.search(current_user.userId, **filters)
    else:
        query = expense_query.history_for(current_user.userId)

    expenses = db.session.scalars(query).all()

    output = StringIO(newline="")
    writer = csv.writer(output)

    # Required CSV columns
    writer.writerow(["Date", "Category", "Description", "Amount"])

    for expense in expenses:
        writer.writerow([
            expense.date.isoformat(),
            safe_csv_value(expense.category.name if expense.category else ""),
            safe_csv_value(expense.description),
            f"{expense.amount:.2f}"
        ])

    # UTF-8 BOM helps Excel display Arabic correctly.
    csv_content = "\ufeff" + output.getvalue()

    filename = f"finpact_expenses_{date.today().isoformat()}.csv"

    return Response(
        csv_content,
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
