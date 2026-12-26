import sqlite3
from datetime import date

import pytest

from dailyetude import create_app
from dailyetude.domain.admin import username_mark
from dailyetude.domain.backup import backup_filename, copy_database

PASSWORD = "midori-2026-kasa"
TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
    "ADMIN_MARK": username_mark("owner"),
}


@pytest.fixture
def app():
    return create_app(TEST_CONFIG)


def make_client(app, username):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": PASSWORD})
    return client


def download(client, password=PASSWORD):
    return client.post("/usage/backup", data={"password": password})


def open_copy(data):
    connection = sqlite3.connect(":memory:")
    connection.deserialize(data)
    return connection


def test_copy_database_keeps_rows():
    source = sqlite3.connect(":memory:")
    source.execute("CREATE TABLE notes (body TEXT)")
    source.execute("INSERT INTO notes VALUES ('雨')")
    source.commit()
    copy = open_copy(copy_database(source))
    assert copy.execute("SELECT body FROM notes").fetchall() == [("雨",)]


def test_backup_filename_has_date():
    assert backup_filename(date(2026, 12, 26)) == "daily-etude-2026-12-26.sqlite3"


def test_owner_can_download_backup(app):
    owner = make_client(app, "owner")
    make_client(app, "bob")
    response = download(owner)
    assert response.status_code == 200
    assert "attachment" in response.headers["Content-Disposition"]
    assert response.headers["Cache-Control"] == "no-store"
    rows = open_copy(response.data).execute("SELECT username FROM users ORDER BY id").fetchall()
    assert rows == [("owner",), ("bob",)]


def test_backup_needs_right_password(app):
    response = download(make_client(app, "owner"), "chigau-2026-kasa")
    assert response.status_code == 400
    assert "パスワードが違います" in response.get_data(as_text=True)


def test_backup_stops_after_ten_failures(app):
    owner = make_client(app, "owner")
    for _ in range(10):
        assert download(owner, "chigau-2026-kasa").status_code == 400
    assert download(owner).status_code == 429


def test_backup_is_404_for_others(app):
    assert download(make_client(app, "bob")).status_code == 404
    assert download(app.test_client()).status_code == 404


def test_privacy_explains_counts_and_backup(app):
    html = app.test_client().get("/privacy").get_data(as_text=True)
    assert "登録した人数、作品の数" in html
    assert "30日以内に消します" in html