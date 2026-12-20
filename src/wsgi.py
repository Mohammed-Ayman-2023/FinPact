"""WSGI entry point for servers and Docker (Bonus 1B).

    flask --app wsgi run --host=0.0.0.0 --cert=adhoc
    gunicorn "wsgi:app"

The configuration comes from FLASK_CONFIG (production in Docker).
"""
import os

from app import create_app

app = create_app(os.environ.get("FLASK_CONFIG", "production"))
