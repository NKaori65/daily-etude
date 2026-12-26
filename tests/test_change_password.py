import pytest

from dailyetude import create_app

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
OLD = "midori-2026-kasa"
NEW = "tsukue-2026-hon"


@pytest.fixture
def app():
    return create_app(TEST_CONFIG)


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": OLD})
    return client


def login(client, password, **options):
    return client.post("/login", data={"username": "alice", "password": password, **options})


def change(client, current=OLD, new=NEW, again=NEW):
    data = {"current_password": current, "new_password": new, "new_password_again": again}
    return client.post("/account", data=data)


def test_account_page_has_password_form(client):
    assert "パスワードを変更する" in client.get("/account").get_data(as_text=True)


def test_change_password_works(client):
    assert change(client).status_code == 302
    assert client.get("/account").status_code == 200
    client.post("/logout")
    assert login(client, OLD).status_code == 400
    assert login(client, NEW).status_code == 302


def test_wrong_current_password_is_rejected(client):
    response = change(client, current="chigau-2026-kasa")
    assert response.status_code == 400
    assert "今のパスワードが違います" in response.get_data(as_text=True)


def test_different_new_passwords_are_rejected(client):
    response = change(client, again="tsukue-2026-hom")
    assert response.status_code == 400
    assert "2回の入力が違います" in response.get_data(as_text=True)


def test_weak_new_password_is_rejected(client):
    response = change(client, new="password1234", again="password1234")
    assert response.status_code == 400
    assert "よくある" in response.get_data(as_text=True)


def test_change_password_stops_after_ten_failures(client):
    for _ in range(10):
        assert change(client, current="chigau-2026-kasa").status_code == 400
    assert change(client).status_code == 429


def test_change_password_logs_out_other_devices(app, client):
    other = app.test_client()
    login(other, OLD, remember="on")
    assert other.get("/account").status_code == 200
    change(client)
    assert other.get("/account").status_code == 302
    assert client.get("/account").status_code == 200