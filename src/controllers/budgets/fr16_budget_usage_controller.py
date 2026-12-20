"""FR-16 Budget usage (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/budget_monitor_model.py (BudgetMonitor)
View:  templates/budgets/fr16_budget_usage_view.html; the dashboard card is templates/dashboard/_fr16_budget_usage_view.html
"""
from datetime import date

from flask import abort, render_template, request
from flask_login import current_user, login_required

from controllers.budgets.budgets_blueprint import budgets_bp, get_current_period
from models.budget_monitor_model import BudgetMonitor


# FR-16: Display budget usage
@budgets_bp.route("/", methods=["GET"])
@login_required
def index():

    period = request.args.get(
        "period",
        get_current_period()
    )

    # Validate the requested period.
    try:
        if not isinstance(period, str) or len(period) != 7:
            raise ValueError

        parsed_period = date(
            int(period[:4]),
            int(period[5:7]),
            1
        )

        if parsed_period.strftime("%Y-%m") != period:
            raise ValueError

    except (ValueError, TypeError, IndexError):
        abort(400)

    usage = BudgetMonitor.usage(
        current_user.userId,
        period
    )

    return render_template(
        "budgets/fr16_budget_usage_view.html",
        usage=usage,
        period=period
    )


