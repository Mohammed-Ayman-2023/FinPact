"""Authentication domain: sign up, log in, log out (FR-01, FR-02)."""
from controllers.auth.routes import auth_bp

BLUEPRINTS = (auth_bp,)
