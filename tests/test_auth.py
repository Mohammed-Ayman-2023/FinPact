"""FR-01, FR-02, CR-1, NFR-02. Owner: Mohammed Ayman."""
import pytest

from extensions import db
from models.user_model import User


def register(client, name="Ali Hassan", email="ali@example.com", password="abc12345", confirm=None):
    return client.post("/auth/register", data={"name": name, "email": email, "password": password,
                                               "confirm": confirm if confirm is not None else password})


# ---------------------------------------------------------------- FR-01
def test_register_success_hashes_password(client, app):
    response = register(client, email="Ali@Example.COM")
    assert response.status_code == 302 and response.location.endswith("/auth/login")
    user = db.session.scalar(db.select(User))
    assert user.email == "ali@example.com"            # stored in lowercase
    assert user.passwordHash.startswith("$2b$")       # bcrypt hash, not the password
    assert "abc12345" not in user.passwordHash


def test_register_duplicate_email_case_insensitive(client):
    register(client, email="ali@mail.com")
    response = register(client, email="ALI@mail.com")
    assert b"This email is already registered" in response.data
    assert db.session.scalar(db.select(db.func.count(User.userId))) == 1


@pytest.mark.parametrize("fields, message", [
    ({"password": "abcdefgh"}, b"at least one letter and one digit"),
    ({"password": "12345678"}, b"at least one letter and one digit"),
    ({"password": "abc1234"}, b"at least 8 characters"),
    ({"confirm": "different1"}, b"Passwords do not match"),
    ({"name": "A"}, b"2 to 50 characters"),
    ({"email": "not-an-email"}, b"valid email"),
    ({"name": ""}, b"Name is required"),
])
def test_register_rejects_invalid_input(client, fields, message):
    response = register(client, **fields)
    assert response.status_code == 200
    assert message in response.data
    assert db.session.scalar(db.select(db.func.count(User.userId))) == 0


# ---------------------------------------------------------------- FR-02
def test_login_success_redirects_to_dashboard(user_factory, login):
    user_factory(email="sara@example.com")
    response = login("SARA@example.com")
    assert response.status_code == 302 and response.location.endswith("/dashboard")


def test_login_generic_error_message(user_factory, login):
    user_factory(email="sara@example.com")
    wrong_password = login("sara@example.com", "Wrong1234")
    unknown_email = login("nobody@example.com")
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert b"Invalid email or password" in wrong_password.data
    assert b"Invalid email or password" in unknown_email.data


@pytest.mark.parametrize("url", ["/dashboard", "/expenses/", "/expenses/add", "/expenses/1/edit", "/expenses/1/delete",
                                 "/expenses/categories", "/shared/", "/shared/new", "/shared/1"])
def test_protected_pages_require_login(client, url):
    response = client.get(url)
    assert response.status_code == 302 and "/auth/login" in response.location


def test_logout_invalidates_session(client, logged_in):
    assert client.get("/dashboard").status_code == 200
    old_cookie = client.get_cookie("session").value
    response = client.post("/auth/logout", follow_redirects=True)
    assert b"You have been logged out" in response.data
    # Replay the cookie copied before logout: the server-side session is gone.
    client.set_cookie("session", old_cookie)
    replay = client.get("/dashboard")
    assert replay.status_code == 302 and "/auth/login" in replay.location


def test_logout_requires_post(client, logged_in):
    assert client.get("/auth/logout").status_code == 405


def test_new_session_id_on_login(client, user_factory, login):
    user_factory(email="sara@example.com")
    client.get("/auth/login")
    before = client.get_cookie("session")
    login("sara@example.com")
    after = client.get_cookie("session")
    assert after is not None and (before is None or before.value != after.value)


def test_session_lifetime_is_30_minutes(app):
    assert app.config["PERMANENT_SESSION_LIFETIME"].total_seconds() == 30 * 60


def test_sql_injection_login_fails(user_factory, login):
    user_factory(email="sara@example.com")
    response = login("' OR '1'='1' --", "' OR '1'='1' --")
    assert response.status_code in (200, 401)
    assert b"Log in to FinPact" in response.data
