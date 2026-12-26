import re
from urllib.parse import parse_qs, urlsplit

import pytest

from dailyetude import create_app
from dailyetude.models import Draft, Work, db

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
}
DRAW_DATA = {"word_count": "1", "genre": ["time"], "length_mode": "140"}
SHARE_DATA = {"direction": "vertical", "ruled": "1", "author": "alice"}


@pytest.fixture
def app():
    app = create_app(TEST_CONFIG)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    client = app.test_client()
    client.post("/register", data={"username": "alice", "password": "midori-2026-kasa"})
    return client


def latest(model):
    db.session.expire_all()
    return db.session.execute(
        db.select(model).order_by(model.id.desc())
    ).scalars().first()


def complete(client, path="/draw", data=DRAW_DATA):
    client.post(path, data=data)
    client.post(f"/drafts/{latest(Draft).id}/save", data={"body": "雨の匂いがした。"})
    return latest(Work)


def work_page(client, work):
    return client.get(f"/works/{work.id}").get_data(as_text=True)


def x_text(html):
    url = re.search(r'href="(https://x\.com/intent/post\?[^"]+)"', html).group(1)
    return parse_qs(urlsplit(url).query)["text"][0]


def test_shared_work_has_x_button(client):
    work = complete(client)
    client.post(f"/works/{work.id}/share", data=SHARE_DATA)
    work = latest(Work)
    html = work_page(client, work)
    assert "Xに投稿する" in html
    assert "URLをコピー" in html
    lines = x_text(html).split("\n")
    assert lines[0] == f"お題《{work.word1}》で書きました"
    assert lines[1] == "140字以内"
    assert lines[2] == "#DailyEtude"
    assert lines[3].endswith(f"/s/{work.share_id}")


def test_daily_work_has_date_in_x_text(client):
    work = complete(client, "/daily", {})
    client.post(f"/works/{work.id}/share", data=SHARE_DATA)
    assert "のデイリーお題《" in x_text(work_page(client, latest(Work)))


def test_unshared_work_has_no_x_button(client):
    work = complete(client)
    assert "Xに投稿する" not in work_page(client, work)


def test_download_page_has_text_to_copy(client):
    work = complete(client)
    html = client.post(f"/works/{work.id}/download", data=SHARE_DATA).get_data(as_text=True)
    assert "投稿用の文をコピー" in html
    assert "#DailyEtude" in html