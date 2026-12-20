"""FR-02 Log in / log out (CONTROLLER). Owner: Mohammed Ayman.

Model: models/user_model.py (User), repositories/user_repository.py
View:  templates/auth/fr02_login_view.html (log out is a POST button in the navbar)
"""
from flask import current_app, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from forms.auth_forms import LoginForm
from controllers.auth.auth_blueprint import auth_bp
from controllers.auth.fr21_account_settings_controller import STAMP_KEY
from repositories import UserRepository

users = UserRepository()


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = users.find_by_email(form.email.data)
        if user is None or not user.check_password(form.password.data):
            # Same message for a wrong email or a wrong password (NFR-02).
            flash("Invalid email or password", "danger")
            return render_template("auth/fr02_login_view.html", form=form), 401
        # New session id on login, so an id from before login cannot be reused.
        session["login_pending"] = True                     # regenerate() only acts on a non-empty session
        current_app.session_interface.regenerate(session)  # old id deleted on the server, new id issued
        session.clear()
        login_user(user)
        session[STAMP_KEY] = user.session_stamp  # FR-21: ties this session to the current password
        session.permanent = True  # expires after PERMANENT_SESSION_LIFETIME of inactivity (30 min)
        return redirect(url_for("dashboard.index"))
    return render_template("auth/fr02_login_view.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.clear()  # the server-side session is emptied, so an old cookie is useless
    flash("You have been logged out", "info")
    return redirect(url_for("auth.login"))
