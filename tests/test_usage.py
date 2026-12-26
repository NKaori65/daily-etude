from datetime import datetime, timedelta

import pytest

from dailyetude import create_app
from dailyetude.domain.admin import recent_start, username_mark
from dailyetude.models import Draft, Work, db, utcnow

TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://",
    "WTF_CSRF_ENABLED": False,
    "ADMIN_MARK": username_mark("owner"),
}
DRAW_DATA = {"word_count": "1", "genre": ["time"], "length_mode": "140"}


@pytest.fixture
def app():
    return create_app(TEST_CONFIG)


def make_client(app, username):
    client = app.test_client()
    client.post("/register", data={"username": username, "password": "midori-2026-kasa"})
    return client


def complete(app, client):
    client.post("/draw", data=DRAW_DATA)
    with app.app_context():
        draft_id = db.session.execute(db.select(db.func.max(Draft.id))).scalar_one()
    client.post(f"/drafts/{draft_id}/save", data={"body": "雨の匂いがした。"})


def usage_page(client):
    return client.get("/usage").get_data(as_text=True)


def test_recent_starts_seven_days_before():
    assert recent_start(datetime(2026, 12, 26, 9, 0)) == datetime(2026, 12, 19, 9, 0)


def test_usage_shows_counts(app):
    owner = make_client(app, "owner")
    bob = make_client(app, "bob")
    make_client(app, "carol")
    complete(app, bob)
    complete(app, bob)
    html = usage_page(owner)
    assert "登録した人：2人" in html
    assert "作品を完成した人：1人" in html
    assert "完成した作品：2作品" in html
    assert "bob" not in html


def test_usage_does_not_count_owner(app):
    owner = make_client(app, "owner")
    complete(app, owner)
    html = usage_page(owner)
    assert "登録した人：0人" in html
    assert "完成した作品：0作品" in html
    assert "まだありません" in html


def test_usage_separates_old_works(app):
    owner = make_client(app, "owner")
    complete(app, make_client(app, "bob"))
    with app.app_context():
        db.session.execute(db.update(Work).values(saved_at=utcnow() - timedelta(days=8)))
        db.session.commit()
    before, recent = usage_page(owner).split("<h2>直近7日</h2>")
    assert "作品を完成した人：1人" in before
    assert "作品を完成した人：0人" in recent


def test_usage_is_404_for_others(app):
    assert make_client(app, "bob").get("/usage").status_code == 404
    assert app.test_client().get("/usage").status_code == 404


def test_account_page_links_to_usage_only_for_owner(app):
    link = 'href="/usage"'
    assert link in make_client(app, "owner").get("/account").get_data(as_text=True)
    assert link not in make_client(app, "bob").get("/account").get_data(as_text=True)