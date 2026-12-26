from datetime import datetime

from dailyetude.domain.login_limit import is_locked, window_start


def test_window_starts_ten_minutes_before():
    now = datetime(2026, 12, 26, 12, 30)
    assert window_start(now) == datetime(2026, 12, 26, 12, 20)


def test_nine_failures_are_not_locked():
    assert is_locked(9) is False


def test_ten_failures_are_locked():
    assert is_locked(10) is True