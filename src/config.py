"""Application configuration (Bonus 1B). Owner: Mohammed Ayman.

create_app(config_name) picks one of these classes by name:
    "development"  local work: debug on, MySQL from .env
    "testing"      pytest: isolated in-memory SQLite database, CSRF off, nothing shared with dev data
    "production"   Docker / server: debug off, SECRET_KEY must come from the environment
Values come from the environment (or the project .env file); nothing is read at import time by the app.
"""
import os
import tempfile
from datetime import timedelta

from dotenv import load_dotenv

# Load .env from the project root (one level above src/).
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-env")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "SQLALCHEMY_DATABASE_URI",
        os.environ.get("DATABASE_URL", "mysql+pymysql://finpact:finpact_pw@localhost:3306/finpact"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # FR-02: the session ends after 30 minutes without any request.
    PERMANENT_SESSION_LIFETIME = timedelta(
        minutes=int(os.environ.get("SESSION_TIMEOUT_MINUTES", "30"))
    )
    SESSION_REFRESH_EACH_REQUEST = True

    # Server-side sessions (Flask-Session): logging out deletes the session on the
    # server, so an old copied cookie cannot be replayed (NFR-02).
    SESSION_TYPE = "cachelib"
    SESSION_PERMANENT = True
    SESSION_FOLDER = os.environ.get(
        "SESSION_FOLDER", os.path.join(tempfile.gettempdir(), "finpact_sessions")
    )

    # Cookie safety (NFR-02). Secure cookies need HTTPS: run with --cert=adhoc.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "true").lower() == "true"
    SESSION_COOKIE_SAMESITE = "Lax"

    WTF_CSRF_ENABLED = True
    EXPENSES_PER_PAGE = 20  # FR-06


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    """Isolated test database: every test gets a fresh in-memory SQLite DB (no MySQL needed)."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False
    SESSION_FOLDER = os.path.join(tempfile.gettempdir(), "finpact_test_sessions")


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

    @staticmethod
    def check(app):
        """Refuse to start in production with the placeholder secret key."""
        if app.config["SECRET_KEY"] in ("", "change-me-in-env"):
            raise RuntimeError("Set SECRET_KEY in the environment before running in production.")


# Kept for older imports (tests before the bonus refactor).
TestConfig = TestingConfig

config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
DEFAULT_CONFIG = "development"


def get_config(config_name=None):
    """Return the config class for a name (or FLASK_CONFIG from the environment). Classes pass through."""
    if isinstance(config_name, type):
        return config_name
    name = (config_name or os.environ.get("FLASK_CONFIG") or DEFAULT_CONFIG).lower()
    try:
        return config_by_name[name]
    except KeyError:
        raise ValueError(f"Unknown configuration {name!r}; choose one of {sorted(config_by_name)}.")
