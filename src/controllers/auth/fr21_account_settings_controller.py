"""FR-21 Account settings: profile and change password (CONTROLLER, bonus). Owner: Mohammed Ayman.

Model: models/user_model.py (User), repositories/user_repository.py, patterns/password_hasher.py
View:  templates/auth/fr21_account_settings_view.html

Rules (SRS v2 FR-21):
- the user can change the name (FR-01 rules); the email is the login id and is shown read-only;
- changing the password needs the current password; the new one follows FR-01 rules and must differ;
- after a change the session id is regenerated, and every OTHER session of that user is ended:
  each session keeps the user's `session_stamp` from login; a request whose stamp no longer matches
  the user's passwordChangedAt is logged out (see end_stale_sessions below).
"""
from flask import Blueprint, current_app, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required, logout_user

from forms.auth_forms import ChangePasswordForm, ProfileForm
from repositories import UserRepository

STAMP_KEY = "pwd_stamp"

account_bp = Blueprint("account", __name__, url_prefix="/auth")
users = UserRepository()


@account_bp.before_app_request
def end_stale_sessions():
    """A session started before the last password change is ended on its next request."""
    if current_user.is_authenticated and session.get(STAMP_KEY, "") != current_user.session_stamp:
        logout_user()
        session.clear()
        flash("Your password was changed. Please log in again.", "info")
        return redirect(url_for("auth.login"))
    return None


def _render(profile_form=None, password_form=None, status=200):
    return render_template("auth/fr21_account_settings_view.html",
                           profile_form=profile_form or ProfileForm(name=current_user.name),
                           password_form=password_form or ChangePasswordForm()), status


@account_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm()
    if form.validate_on_submit():
        users.update_name(current_user, form.name.data)
        flash("Your name was updated.", "success")
        return redirect(url_for("account.profile"))
    if form.is_submitted():
        return _render(profile_form=form, status=400)
    return _render()


@account_bp.route("/password", methods=["POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if not form.validate_on_submit():
        return _render(password_form=form, status=400)
    if not current_user.check_password(form.current_password.data):
        form.current_password.errors.append("Current password is incorrect.")
        return _render(password_form=form, status=400)
    if current_user.check_password(form.new_password.data):
        form.new_password.errors.append("The new password must be different from the current one.")
        return _render(password_form=form, status=400)

    users.change_password(current_user, form.new_password.data)
    # New session id for this browser, carrying the new stamp; older sessions no longer match.
    current_app.session_interface.regenerate(session)
    session[STAMP_KEY] = current_user.session_stamp
    flash("Password changed. Other sessions were logged out.", "success")
    return redirect(url_for("account.profile"))
