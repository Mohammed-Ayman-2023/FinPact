"""AuthController: register, login, logout (FR-01, FR-02). Owner: Mohammed Ayman."""
from flask import Blueprint, current_app, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from forms.auth_forms import LoginForm, RegisterForm
from controllers.auth.account import STAMP_KEY
from repositories import UserRepository

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
users = UserRepository()


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        if users.find_by_email(form.email.data):
            form.email.errors.append("This email is already registered")
        else:
            users.create(form.name.data, form.email.data, form.password.data)
            flash("Account created. Please log in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/fr01_register_view.html", form=form)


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
            return render_template("auth/login.html", form=form), 401
        # New session id on login, so an id from before login cannot be reused.
        session["login_pending"] = True                     # regenerate() only acts on a non-empty session
        current_app.session_interface.regenerate(session)  # old id deleted on the server, new id issued
        session.clear()
        login_user(user)
        session[STAMP_KEY] = user.session_stamp  # FR-21: ties this session to the current password
        session.permanent = True  # expires after PERMANENT_SESSION_LIFETIME of inactivity (30 min)
        return redirect(url_for("dashboard.index"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.clear()  # the server-side session is emptied, so an old cookie is useless
    flash("You have been logged out", "info")
    return redirect(url_for("auth.login"))
