import re
import unicodedata

USERNAME_PATTERN = re.compile(r"[a-z0-9_]{3,20}")
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
MIN_KINDS = 5
MIN_REST = 6
COMMON_PARTS = re.compile(
    r"password|passw0rd|p@ssw0rd|qwertyuiop|qwerty|asdfgh|zxcvbn|1q2w3e4r5t6y|1q2w3e4r|1qaz2wsx"
    r"|abcdef|abcd|abc|admin|login|welcome|iloveyou|sakura|sunshine|princess|football"
    r"|dragon|monkey|dailyetude"
    r"|1234567890|123456789|12345678|1234567|123456|12345|1234|123|(?:19|20)\d\d"
)


def normalize_username(username):
    return unicodedata.normalize("NFKC", username).strip().lower()


def validate_username(username):
    if not USERNAME_PATTERN.fullmatch(username):
        return "ユーザー名は半角英数字と _ で、3〜20字にしてください"
    return None


def is_common_password(password):
    if len(set(password)) < MIN_KINDS:
        return True
    if not COMMON_PARTS.search(password):
        return False
    return len(COMMON_PARTS.sub("", password)) < MIN_REST


def validate_password(password, username):
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        return f"パスワードは{PASSWORD_MIN_LENGTH}〜{PASSWORD_MAX_LENGTH}字にしてください"
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        return "パスワードには、英字と数字の両方を入れてください"
    lowered = password.lower()
    if username in lowered:
        return "パスワードにユーザー名を入れないでください"
    if is_common_password(lowered):
        return "よくあるパスワードのため使えません。ほかの言葉も組み合わせてください"
    return None