"""Authentication domain: sign up, log in, log out (FR-01, FR-02) and account settings (FR-21)."""
from controllers.auth import fr01_register_controller, fr02_login_logout_controller  # noqa: F401  (register routes)
from controllers.auth.fr21_account_settings_controller import account_bp
from controllers.auth.auth_blueprint import auth_bp

BLUEPRINTS = (auth_bp, account_bp)
