"""FR-01 Register (CONTROLLER). Owner: Mohammed Ayman.

Model: models/user_model.py (User), repositories/user_repository.py
View:  templates/auth/fr01_register_view.html
"""
from flask import flash, redirect, render_template, url_for
from flask_login import current_user

from controllers.auth.auth_blueprint import auth_bp
from forms.auth_forms import RegisterForm
from repositories import UserRepository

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
