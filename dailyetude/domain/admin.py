from datetime import timedelta
from hashlib import sha256

ADMIN_MARK = "037c0ae004ca1a8588fccf89a9a2cd28b70f75131d2eae285108cede10421184"
RECENT_DAYS = 7


def username_mark(username):
    return sha256(username.encode("utf-8")).hexdigest()


def recent_start(now):
    return now - timedelta(days=RECENT_DAYS)