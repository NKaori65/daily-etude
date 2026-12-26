import pytest

from dailyetude import create_app, set_secret_key


@pytest.fixture
def app():
    return create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})


@pytest.fixture
def client(app):
    return app.test_client()


def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_index_shows_app_name(client):
    response = client.get("/")
    assert "Daily Etude" in response.get_data(as_text=True)


def test_secret_key_is_created_without_server_setting(app, tmp_path, monkeypatch):
    monkeypatch.delenv("DAILYETUDE_SECRET_KEY", raising=False)
    set_secret_key(app, tmp_path)
    key = (tmp_path / "secret_key.txt").read_text(encoding="ascii")
    assert len(key) == 64
    assert app.config["SECRET_KEY"] == key