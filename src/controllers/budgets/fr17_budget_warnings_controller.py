
"""FR-17 Budget warnings and notifications (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/budget_warnings_model.py (check_thresholds), models/budget_notification_model.py (BudgetNotification),
       repositories/notification_repository.py
View:  templates/notifications/fr17_budget_warnings_view.html; the dashboard card is
       templates/dashboard/_fr17_budget_warnings_view.html
"""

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
from sqlalchemy.exc import SQLAlchemyError

from repositories import NotificationRepository, ReminderRepository


notification_repo = NotificationRepository()
reminder_repo = ReminderRepository()  # FR-24: payment reminders are shown here too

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

    notification = notification_repo.get(notification_id)

    if notification is None:
        abort(404)

    if notification_repo.owner_id(notification) != current_user.userId:
        abort(403)

    return notification


# FR-17: Display the user's notifications
@notifications_bp.route("/", methods=["GET"])
@login_required
def index():

    notifications = notification_repo.list_for_user(current_user.userId)
    reminders = reminder_repo.list_for_user(current_user.userId)

    form = NotificationActionForm()

    unread_count = sum(
        1 for notification in notifications
        if not notification.isRead
    ) + sum(1 for reminder in reminders if not reminder.isRead)

    return render_template(
        "notifications/fr17_budget_warnings_view.html",
        notifications=notifications,
        reminders=reminders,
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
        notification_repo.commit()

        flash("Notification marked as read.", "success")

    except SQLAlchemyError:
        notification_repo.rollback()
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
        notifications = notification_repo.unread_for_user(current_user.userId)

        for notification in notifications:
            notification.isRead = True

        for reminder in reminder_repo.unread_for_user(current_user.userId):
            reminder.isRead = True

        notification_repo.commit()

        flash("All notifications marked as read.", "success")

    except SQLAlchemyError:
        notification_repo.rollback()
        flash(
            "An error occurred while updating notifications.",
            "danger"
        )

    return redirect(url_for("notifications.index"))


@notifications_bp.app_context_processor
def inject_unread_count():
    """FR-17: unread count for the navbar badge on every page."""
    from flask_login import current_user

    if current_user.is_authenticated:
        return {"nav_unread_count": notification_repo.unread_count(current_user.userId)
                + reminder_repo.unread_count(current_user.userId)}
    return {"nav_unread_count": 0}


# FR-24 (bonus): mark one payment reminder as read
@notifications_bp.route("/reminders/<int:reminder_id>/read", methods=["POST"])
@login_required
def mark_reminder_read(reminder_id):
    if not NotificationActionForm().validate_on_submit():
        abort(400)
    reminder = reminder_repo.get(reminder_id)
    if reminder is None:
        abort(404)
    if reminder.toUserId != current_user.userId:
        abort(403)
    try:
        reminder.isRead = True
        reminder_repo.commit()
        flash("Reminder marked as read.", "success")
    except SQLAlchemyError:
        reminder_repo.rollback()
        flash("An error occurred while updating the reminder.", "danger")
    return redirect(url_for("notifications.index"))
