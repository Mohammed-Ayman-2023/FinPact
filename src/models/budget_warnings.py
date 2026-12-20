
"""Budget warning generation (FR-17)."""

from datetime import datetime

from sqlalchemy import select

from extensions import db
from models.budget_monitor import BudgetMonitor
from models.budget_notification import BudgetNotification


def check_thresholds(user_id, period):
    """
    Check monthly budget and category limits.

    Creates at most one notification for each threshold (80 or 100)
    for the monthly budget or an individual category limit.

    If usage reaches 100% or more without a previous notification,
    only the 100% notification is created.

    The caller is responsible for committing the transaction.
    """

    usage = BudgetMonitor.usage(user_id, period)

    if usage["budget"] is None:
        return []

    month_name = datetime.strptime(
        period, "%Y-%m"
    ).strftime("%B %Y")

    new_notifications = []

    def create_notification(
        message,
        threshold,
        budget_id,
        limit_id=None
    ):
        """Create a notification only if it does not already exist."""

        query = select(BudgetNotification).where(
            BudgetNotification.budgetId == budget_id,
            BudgetNotification.thresholdReached == threshold
        )

        if limit_id is None:
            # Only match actual overall-budget notifications.
            # Category notifications whose limits were deleted
            # must not block a new overall-budget notification.
            query = query.where(
                BudgetNotification.limitId.is_(None),
                BudgetNotification.message.like(
                    "You have used % of your monthly budget%"
                )
            )
        else:
            query = query.where(
                BudgetNotification.limitId == limit_id
            )

        existing = db.session.scalar(query)

        if existing is not None:
            return

        notification = BudgetNotification(
            message=message,
            thresholdReached=threshold,
            budgetId=budget_id,
            limitId=limit_id,
            isRead=False
        )

        db.session.add(notification)
        new_notifications.append(notification)

    budget = usage["budget"]
    budget_percent = usage["percent"]

    # Check the overall monthly budget.
    if budget_percent >= 100:
        create_notification(
            message=(
                f"You have used {budget_percent}% of your "
                f"monthly budget for {month_name} "
                f"(EGP {usage['spent']} of "
                f"EGP {budget.totalAmount})."
            ),
            threshold=100,
            budget_id=budget.budgetId
        )

    elif budget_percent >= 80:
        create_notification(
            message=(
                f"You have used {budget_percent}% of your "
                f"monthly budget for {month_name} "
                f"(EGP {usage['spent']} of "
                f"EGP {budget.totalAmount})."
            ),
            threshold=80,
            budget_id=budget.budgetId
        )

    # Check every category spending limit.
    for item in usage["limits"]:

        percent = item["percent"]
        category_limit = item["limit"]

        if percent >= 100:
            threshold = 100

        elif percent >= 80:
            threshold = 80

        else:
            continue

        message = (
            f"You have used {percent}% of your "
            f"{item['category_name']} limit for {month_name} "
            f"(EGP {item['spent']} of "
            f"EGP {item['limit_amount']})."
        )

        create_notification(
            message=message,
            threshold=threshold,
            budget_id=budget.budgetId,
            limit_id=category_limit.limitId
        )

    return new_notifications
