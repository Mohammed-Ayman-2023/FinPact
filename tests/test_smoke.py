"""Smoke tests: the app factory starts and pages respond. Owner: Mohammed Ayman (issue #1)."""
from app import create_app
from config import TestConfig


def test_app_starts_and_unknown_page_is_friendly():
    app = create_app(TestConfig)
    client = app.test_client()

    response = client.get("/nope")

    assert response.status_code == 404
    assert b"Page not found" in response.data
    assert b"Traceback" not in response.data


def test_login_page_loads(client):
    assert client.get("/auth/login").status_code == 200
