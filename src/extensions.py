"""Extension instances. They are bound to the app in create_app(). Owner: Mohammed Ayman.

The user loader lives in models/user_model.py (FR-02).
"""
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_session import Session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
bcrypt = Bcrypt()
csrf = CSRFProtect()
server_session = Session()

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to continue."
login_manager.login_message_category = "info"
