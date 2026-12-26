import sqlite3


def copy_database(source):
    copy = sqlite3.connect(":memory:")
    try:
        source.backup(copy)
        return copy.serialize()
    finally:
        copy.close()


def backup_filename(day):
    return f"daily-etude-{day:%Y-%m-%d}.sqlite3"