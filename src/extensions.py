"""Extension instances. They are bound to the app in create_app()."""
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


@login_manager.user_loader
def load_user(_user_id):
    """Authentication #5 replaces this once the User model exists."""
    return None


bcrypt = Bcrypt()
csrf = CSRFProtect()
