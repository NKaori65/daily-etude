import os


def find_key(server_key, path, make_key):
    if server_key:
        return server_key
    try:
        file_no = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return read_key(path)
    key = make_key()
    with os.fdopen(file_no, "w", encoding="ascii") as file:
        file.write(key)
    return key


def read_key(path):
    with open(path, encoding="ascii") as file:
        key = file.read().strip()
    if not key:
        raise ValueError(f"鍵のファイルが空です: {path}")
    return key