"""Application configuration loaded from the project .env file. Owner: Mohammed Ayman."""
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


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False
    SESSION_FOLDER = os.path.join(tempfile.gettempdir(), "finpact_test_sessions")
