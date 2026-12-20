"""Register and login forms (FR-01, FR-02). Owner: Mohammed Ayman."""
from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp


class RegisterForm(FlaskForm):
    name = StringField("Name", filters=[lambda s: s.strip() if s else s],
                       validators=[DataRequired("Name is required."),
                                   Length(2, 50, "Name must be 2 to 50 characters.")])
    email = EmailField("Email", filters=[lambda s: s.strip().lower() if s else s],
                       validators=[DataRequired("Email is required."),
                                   Email("Enter a valid email address.", check_deliverability=False),
                                   Length(max=100)])
    password = PasswordField("Password", validators=[
        DataRequired("Password is required."),
        Length(min=8, message="Password must be at least 8 characters."),
        Regexp(r"^(?=.*[A-Za-z])(?=.*\d).+$", message="Password must contain at least one letter and one digit."),
    ])
    confirm = PasswordField("Confirm password", validators=[
        DataRequired("Please confirm your password."),
        EqualTo("password", "Passwords do not match."),
    ])
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired("Email is required.")])
    password = PasswordField("Password", validators=[DataRequired("Password is required.")])
    submit = SubmitField("Log in")


# ---------------------------------------------------------------- FR-21 (bonus)
class ProfileForm(FlaskForm):
    """Change the display name (same rules as FR-01). The email is shown but not editable."""
    name = StringField("Name", filters=[lambda s: s.strip() if s else s],
                       validators=[DataRequired("Name is required."),
                                   Length(2, 50, "Name must be 2 to 50 characters.")])
    submit = SubmitField("Save name")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Current password", validators=[DataRequired("Enter your current password.")])
    new_password = PasswordField("New password", validators=[
        DataRequired("Enter a new password."),
        Length(min=8, message="Password must be at least 8 characters."),
        Regexp(r"^(?=.*[A-Za-z])(?=.*\d).+$", message="Password must contain at least one letter and one digit."),
    ])
    confirm = PasswordField("Confirm new password", validators=[
        DataRequired("Please confirm your new password."),
        EqualTo("new_password", "Passwords do not match."),
    ])
    submit = SubmitField("Change password")
