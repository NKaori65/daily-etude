import pytest

from dailyetude import create_app


@pytest.fixture
def html():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    return app.test_client().get("/privacy").get_data(as_text=True)


def test_privacy_mentions_server_admin(html):
    assert "サーバーの管理者" in html


def test_privacy_explains_login_limit(html):
    assert "10回続けて間違えると" in html


def test_privacy_explains_text_for_screen_reader(html):
    assert "読み上げ" in html