import pytest

from dailyetude import create_app


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    return app.test_client()


def get_html(client, path):
    response = client.get(path)
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_guide_page_is_open_without_login(client):
    html = get_html(client, "/guide")
    assert "<title>使い方｜Daily Etude</title>" in html
    assert "完成した作品は、あとから編集できません" in html


def test_guide_page_has_contact(client):
    assert 'href="https://x.com/DailyEtude"' in get_html(client, "/guide")


def test_footer_shows_guide_before_privacy(client):
    footer = get_html(client, "/guide").split("<footer>")[1]
    assert footer.index('href="/guide"') < footer.index('href="/privacy"')


def test_welcome_page_shows_four_steps(client):
    html = get_html(client, "/")
    for step in ("お題を引く", "書く", "記録する", "シェアする"):
        assert f"<h3>{step}</h3>" in html