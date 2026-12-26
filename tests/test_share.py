from datetime import date
from urllib.parse import parse_qs, urlsplit

import pytest

from dailyetude.domain.share import (
    heading_text, info_text, new_share_id, normalize_author, post_text, x_post_url,
)


def test_author_strips_spaces():
    assert normalize_author("  alice  ") == "alice"


def test_author_joins_inner_spaces():
    assert normalize_author("あ  い\nう") == "あ い う"


def test_author_empty_is_empty():
    assert normalize_author("") == ""


def test_author_ten_chars_is_ok():
    assert normalize_author("あ" * 10) == "あ" * 10


def test_author_eleven_chars_is_rejected():
    with pytest.raises(ValueError):
        normalize_author("あ" * 11)


def test_heading_one_word():
    assert heading_text("雨", None, None) == "お題《雨》"


def test_heading_two_words():
    assert heading_text("雨", "待ち合わせ", None) == "お題《雨》／《待ち合わせ》"


def test_heading_daily():
    assert heading_text("雨", None, date(2026, 12, 16)) == "12/16のデイリーお題《雨》"


def test_info_without_rule():
    assert info_text(500, 180, None) == "500字以内・180字・縛りなし"


def test_info_with_rule():
    assert info_text(140, 120, "no_katakana") == "140字以内・120字・カタカナ禁止"


def test_new_share_id_is_long_and_different():
    first = new_share_id()
    second = new_share_id()
    assert len(first) >= 20
    assert first != second


def test_post_text_without_rule():
    assert post_text("お題《雨》", 140, None) == "お題《雨》で書きました\n140字以内\n#DailyEtude"


def test_post_text_with_rule():
    text = post_text("お題《雨》", 1000, "no_katakana")
    assert text == "お題《雨》で書きました\n1000字以内・縛り：カタカナ禁止\n#DailyEtude"


def test_post_text_ends_with_url():
    text = post_text("お題《雨》", 140, None, "https://example.com/s/abc")
    assert text.endswith("\n#DailyEtude\nhttps://example.com/s/abc")


def test_x_post_url_keeps_whole_text():
    text = post_text("お題《雨》", 140, None, "https://example.com/s/abc")
    url = x_post_url(text)
    assert url.startswith("https://x.com/intent/post?")
    assert parse_qs(urlsplit(url).query)["text"] == [text]