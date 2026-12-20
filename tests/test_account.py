"""FR-21 (bonus): profile and change password. Owner: Mohammed Ayman."""
from extensions import db
from models.user_model import User

from conftest import PASSWORD

NEW = "NewSecret456"


def change(client, current=PASSWORD, new=NEW, confirm=None):
    return client.post("/auth/password", data={"current_password": current, "new_password": new,
                                               "confirm": confirm or new})


def test_profile_page_shows_name_and_read_only_email(client, logged_in):
    page = client.get("/auth/profile").get_data(as_text=True)
    assert "Account settings" in page and "mohammed@example.com" in page and "readonly" in page


def test_update_name(client, logged_in):
    r = client.post("/auth/profile", data={"name": "  Mo Ayman "}, follow_redirects=True)
    assert r.status_code == 200 and "Your name was updated." in r.get_data(as_text=True)
    assert db.session.get(User, logged_in.userId).name == "Mo Ayman"


def test_invalid_name_rejected(client, logged_in):
    r = client.post("/auth/profile", data={"name": "M"})
    assert r.status_code == 400 and "2 to 50 characters" in r.get_data(as_text=True)
    assert db.session.get(User, logged_in.userId).name == "Mohammed Ayman"


def test_wrong_current_password_rejected(client, logged_in):
    old_hash = logged_in.passwordHash
    r = change(client, current="Wrong999")
    assert r.status_code == 400 and "Current password is incorrect." in r.get_data(as_text=True)
    assert db.session.get(User, logged_in.userId).passwordHash == old_hash


def test_new_password_must_follow_rules_and_differ(client, logged_in):
    assert "at least 8 characters" in change(client, new="abc1").get_data(as_text=True)
    assert "do not match" in change(client, confirm="Other1234").get_data(as_text=True)
    r = change(client, new=PASSWORD)
    assert r.status_code == 400 and "must be different" in r.get_data(as_text=True)


def test_change_password_updates_hash_and_keeps_this_session(client, logged_in, login):
    old_hash = logged_in.passwordHash
    r = change(client)
    assert r.status_code == 302
    user = db.session.get(User, logged_in.userId)
    assert user.passwordHash != old_hash and NEW not in user.passwordHash and user.passwordChangedAt is not None
    assert client.get("/dashboard").status_code == 200          # this browser stays logged in
    client.post("/auth/logout")
    assert login("mohammed@example.com", PASSWORD).status_code == 401
    assert login("mohammed@example.com", NEW).status_code == 302


def test_other_sessions_are_logged_out_after_change(app, client, logged_in):
    other = app.test_client()                                    # a second browser, logged in before the change
    other.post("/auth/login", data={"email": "mohammed@example.com", "password": PASSWORD})
    assert other.get("/dashboard").status_code == 200
    change(client)
    r = other.get("/dashboard")
    assert r.status_code == 302 and "/auth/login" in r.headers["Location"]
    assert other.get("/dashboard").status_code == 302          # still logged out


def test_account_pages_need_login(client):
    for url in ("/auth/profile",):
        r = client.get(url)
        assert r.status_code == 302 and "/auth/login" in r.headers["Location"]
    assert client.post("/auth/password", data={}).status_code == 302
