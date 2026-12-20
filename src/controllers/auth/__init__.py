"""Authentication domain: sign up, log in, log out (FR-01, FR-02) and account settings (FR-21)."""
from controllers.auth.account import account_bp
from controllers.auth.routes import auth_bp

BLUEPRINTS = (auth_bp, account_bp)
