
"""Budget notification routes (FR-17)."""

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    abort,
    flash
)
from flask_login import login_required, current_user
from flask_wtf import FlaskForm
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from extensions import db
from models.budget import Budget
from models.budget_notification import BudgetNotification


notifications_bp = Blueprint(
    "notifications",
    __name__,
    url_prefix="/notifications"
)


class NotificationActionForm(FlaskForm):
    """CSRF-protected form for notification actions."""
    pass


def get_user_notification(notification_id):
    """Return a notification only if it belongs to the current user."""

    notification = db.session.get(
        BudgetNotification,
        notification_id
    )

    if notification is None:
        abort(404)

    budget = db.session.get(
        Budget,
        notification.budgetId
    )

    if budget is None or budget.userId != current_user.userId:
        abort(403)

    return notification


# FR-17: Display the user's notifications
@notifications_bp.route("/", methods=["GET"])
@login_required
def index():

    notifications = db.session.scalars(
        select(BudgetNotification)
        .join(
            Budget,
            BudgetNotification.budgetId == Budget.budgetId
        )
        .where(Budget.userId == current_user.userId)
        .order_by(
            BudgetNotification.createdAt.desc(),
            BudgetNotification.notificationId.desc()
        )
    ).all()

    form = NotificationActionForm()

    unread_count = sum(
        1 for notification in notifications
        if not notification.isRead
    )

    return render_template(
        "notifications/index.html",
        notifications=notifications,
        unread_count=unread_count,
        form=form
    )


# FR-17: Mark one notification as read
@notifications_bp.route(
    "/<int:notification_id>/read",
    methods=["POST"]
)
@login_required
def mark_read(notification_id):

    form = NotificationActionForm()

    if not form.validate_on_submit():
        abort(400)

    notification = get_user_notification(notification_id)

    if notification.isRead:
        flash("Notification is already marked as read.", "info")
        return redirect(url_for("notifications.index"))

    try:
        notification.isRead = True
        db.session.commit()

        flash("Notification marked as read.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash(
            "An error occurred while updating the notification.",
            "danger"
        )

    return redirect(url_for("notifications.index"))


# FR-17: Mark all notifications as read
@notifications_bp.route(
    "/read-all",
    methods=["POST"]
)
@login_required
def mark_all_read():

    form = NotificationActionForm()

    if not form.validate_on_submit():
        abort(400)

    try:
        notifications = db.session.scalars(
            select(BudgetNotification)
            .join(
                Budget,
                BudgetNotification.budgetId == Budget.budgetId
            )
            .where(
                Budget.userId == current_user.userId,
                BudgetNotification.isRead.is_(False)
            )
        ).all()

        for notification in notifications:
            notification.isRead = True

        db.session.commit()

        flash("All notifications marked as read.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash(
            "An error occurred while updating notifications.",
            "danger"
        )

    return redirect(url_for("notifications.index"))


@notifications_bp.app_context_processor
def inject_unread_count():
    """FR-17: unread count for the navbar badge on every page."""
    from flask_login import current_user

    from models.budget_notification import BudgetNotification

    if current_user.is_authenticated:
        return {"nav_unread_count": BudgetNotification.unread_count(current_user.userId)}
    return {"nav_unread_count": 0}
