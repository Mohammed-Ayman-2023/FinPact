
"""FR-22 Export personal expenses to CSV (CONTROLLER, bonus). Owner: Jumana Mostafa Kamel.

Model: repositories/expense_repository.py, models/personal_expense_model.py
View:  templates/expenses/_fr22_csv_export_view.html (button in the FR-06 history page); the response is a .csv file
"""

import csv
from datetime import date
from io import StringIO

from flask import Blueprint, Response, abort, request
from flask_login import current_user, login_required
from forms.filter_form import FilterForm
from repositories import ExpenseRepository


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
    else:
        filters = {}

    expenses = ExpenseRepository().list_for_user(current_user.userId, **filters)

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
