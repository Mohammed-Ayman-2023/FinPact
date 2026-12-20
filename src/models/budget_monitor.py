
"""Budget usage calculations (FR-16)."""

from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from extensions import db
from models.budget import Budget
from models.personal_expense import PersonalExpense


class BudgetMonitor:
    """Calculate monthly budget and category usage from current expenses."""

    @staticmethod
    def _percentage(spent, limit):
        """Return usage percentage rounded to one decimal place."""

        if limit <= Decimal("0.00"):
            return Decimal("0.0")

        return (
            spent / limit * Decimal("100")
        ).quantize(Decimal("0.1"))

    @staticmethod
    def _state(percent):
        """Return Normal, Warning, or Exceeded."""

        if percent >= Decimal("100.0"):
            return "Exceeded"

        if percent >= Decimal("80.0"):
            return "Warning"

        return "Normal"

    @classmethod
    def usage(cls, user_id, period):
        """
        Calculate monthly budget usage.

        Returns a dictionary containing:
        budget, period, spent, remaining, percent, state, and limits.

        All usage values are calculated from current expense records.
        They are not stored in the database.
        """

        try:
            if not isinstance(period, str) or len(period) != 7:
                raise ValueError

            year, month = map(int, period.split("-"))

            if not 1 <= month <= 12:
                raise ValueError

            if date(year, month, 1).strftime("%Y-%m") != period:
                raise ValueError

        except (ValueError, TypeError):
            raise ValueError("Period must use YYYY-MM format.")

        start_date = date(year, month, 1)

        end_date = date(
            year,
            month,
            monthrange(year, month)[1]
        )

        budget = Budget.for_user_period(user_id, period)

        if budget is None:
            return {
                "budget": None,
                "period": period,
                "spent": Decimal("0.00"),
                "remaining": None,
                "percent": Decimal("0.0"),
                "state": "Normal",
                "limits": []
            }

        # One grouped query for all category spending in this month.
        spending_rows = db.session.execute(
            select(
                PersonalExpense.categoryId,
                func.sum(PersonalExpense.amount)
            )
            .where(
                PersonalExpense.userId == user_id,
                PersonalExpense.date >= start_date,
                PersonalExpense.date <= end_date
            )
            .group_by(PersonalExpense.categoryId)
        ).all()

        spending_by_category = {
            category_id: Decimal(str(total or 0))
            for category_id, total in spending_rows
        }

        total_spent = sum(
            spending_by_category.values(),
            Decimal("0.00")
        )

        budget_total = Decimal(str(budget.totalAmount))

        budget_remaining = budget_total - total_spent

        budget_percent = cls._percentage(
            total_spent,
            budget_total
        )

        limit_results = []

        for category_limit in budget.category_limits:

            category_spent = spending_by_category.get(
                category_limit.categoryId,
                Decimal("0.00")
            )

            limit_amount = Decimal(
                str(category_limit.limitAmount)
            )

            remaining = limit_amount - category_spent

            percent = cls._percentage(
                category_spent,
                limit_amount
            )

            limit_results.append({
                "limit": category_limit,
                "category": category_limit.category,
                "category_name": category_limit.category.name,
                "spent": category_spent,
                "limit_amount": limit_amount,
                "remaining": remaining,
                "percent": percent,
                "state": cls._state(percent)
            })

        return {
            "budget": budget,
            "period": period,
            "spent": total_spent,
            "remaining": budget_remaining,
            "percent": budget_percent,
            "state": cls._state(budget_percent),
            "limits": limit_results
        }
