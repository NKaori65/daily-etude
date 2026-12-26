import pytest

from dailyetude.domain.account import (
    normalize_username,
    validate_password,
    validate_username,
)


def test_normalize_username_strips_and_lowers():
    assert normalize_username("  Alice_01 ") == "alice_01"


def test_normalize_username_makes_full_width_half_width():
    assert normalize_username(" ＡＬＩＣＥ＿０１ ") == "alice_01"


def test_valid_username_has_no_error():
    assert validate_username("alice_01") is None


def test_username_with_2_chars_is_error():
    assert validate_username("ab") is not None


def test_username_with_3_and_20_chars_is_ok():
    assert validate_username("abc") is None
    assert validate_username("a" * 20) is None


def test_username_with_21_chars_is_error():
    assert validate_username("a" * 21) is not None


def test_username_with_japanese_is_error():
    assert validate_username("たろう") is not None


def test_username_with_full_width_letters_is_error():
    assert validate_username("ａｂｃ") is not None


def test_username_with_hyphen_is_error():
    assert validate_username("abc-def") is not None


def test_password_with_12_chars_is_ok():
    assert validate_password("midori7kasa9", "alice") is None


def test_password_with_11_chars_is_error():
    assert "12" in validate_password("midori7kasa", "alice")


def test_password_over_128_chars_is_error():
    password = "midori7kasa9" + "x" * 116
    assert validate_password(password, "alice") is None
    assert "128" in validate_password(password + "x", "alice")


def test_password_without_digit_is_error():
    assert "数字" in validate_password("midori-no-kasa", "alice")


def test_password_without_letter_is_error():
    assert "英字" in validate_password("8302-5917-4460", "alice")


def test_password_with_username_is_error():
    assert "ユーザー名" in validate_password("Alice-kasa-83", "alice")


@pytest.mark.parametrize("password", [
    "password1234", "Password12345", "qwerty123456", "1q2w3e4r5t6y",
    "abcd12345678", "aaaaaaaaaaa1", "dailyetude2026",
])
def test_common_password_is_error(password):
    assert "よくある" in validate_password(password, "alice")


def test_common_word_with_other_words_is_ok():
    assert validate_password("password-midori-83", "alice") is None