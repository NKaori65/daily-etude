from datetime import timedelta

import pytest

from dailyetude import create_app
from dailyetude.models import LoginFailure, db, utcnow

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": "midori-2026-kasa"})
    client.post("/logout")
    return client


def login(client, password="midori-2026-kasa", **options):
    return client.post("/login", data={"username": "alice", "password": password, **options})


def fail(client, times):
    return [login(client, "wrongpass1").status_code for _ in range(times)]


def count_failures():
    return db.session.execute(
        db.select(db.func.count()).select_from(LoginFailure)
    ).scalar_one()


def test_login_cookies_are_protected(client):
    cookies = login(client, remember="on").headers.getlist("Set-Cookie")
    for name in ("dailyetude_session", "dailyetude_remember"):
        cookie = next(c for c in cookies if c.startswith(name + "="))
        assert "Secure" in cookie
        assert "HttpOnly" in cookie
        assert "SameSite=Lax" in cookie


def test_pages_have_security_headers(client):
    headers = client.get("/").headers
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "SAMEORIGIN"
    assert headers["Referrer-Policy"] == "same-origin"


def test_login_stops_after_ten_failures(client):
    assert fail(client, 10) == [400] * 10
    response = login(client)
    assert response.status_code == 429
    assert "10分" in response.get_data(as_text=True)


def test_login_works_again_after_ten_minutes(client):
    fail(client, 10)
    db.session.execute(
        db.update(LoginFailure).values(failed_at=utcnow() - timedelta(minutes=11))
    )
    db.session.commit()
    assert login(client).status_code == 302


def test_successful_login_clears_failures(client):
    fail(client, 9)
    assert count_failures() == 9
    assert login(client).status_code == 302
    assert count_failures() == 0


def test_unusable_username_is_not_recorded(client):
    data = {"username": "あ" * 1000, "password": "wrongpass1"}
    assert client.post("/login", data=data).status_code == 400
    assert count_failures() == 0