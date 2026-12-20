"""Authentication domain: sign up, log in, log out (FR-01, FR-02) and account settings (FR-21)."""
from controllers.auth import fr01_register_controller  # noqa: F401  (registers the FR-01 routes)
from controllers.auth.account import account_bp
from controllers.auth.auth_blueprint import auth_bp
from controllers.auth.routes import auth_bp as _auth_bp  # noqa: F401  (FR-02 routes)

BLUEPRINTS = (auth_bp, account_bp)
