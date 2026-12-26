import pytest

from dailyetude.domain.keys import find_key


def test_find_key_creates_file(tmp_path):
    path = tmp_path / "key.txt"
    assert find_key(None, path, lambda: "abc") == "abc"
    assert path.read_text(encoding="ascii") == "abc"


def test_find_key_reads_same_key_next_time(tmp_path):
    path = tmp_path / "key.txt"
    find_key(None, path, lambda: "first")
    assert find_key(None, path, lambda: "second") == "first"


def test_find_key_uses_server_setting(tmp_path):
    path = tmp_path / "key.txt"
    assert find_key("server", path, lambda: "abc") == "server"
    assert not path.exists()


def test_find_key_rejects_empty_file(tmp_path):
    path = tmp_path / "key.txt"
    path.write_text("", encoding="ascii")
    with pytest.raises(ValueError):
        find_key(None, path, lambda: "abc")