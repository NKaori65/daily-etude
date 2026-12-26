from datetime import timedelta

MAX_FAILURES = 10
WINDOW_MINUTES = 10


def window_start(now):
    return now - timedelta(minutes=WINDOW_MINUTES)


def is_locked(failure_count):
    return failure_count >= MAX_FAILURES