import sqlite3

from models import Account, Application, FeedItem

DB_PATH = "beagle.db"

SCHEMA_SQL = """
    CREATE TABLE IF NOT EXISTS accounts (
        email TEXT PRIMARY KEY,
        color TEXT NOT NULL,
        msgs INTEGER NOT NULL,
        last TEXT NOT NULL,
        owner TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS apps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL,
        company TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL,
        applied TEXT NOT NULL,
        updated TEXT NOT NULL,
        account TEXT NOT NULL,
        from_email TEXT NOT NULL,
        subject TEXT NOT NULL,
        snippet TEXT NOT NULL,
        kind TEXT NOT NULL,
        confidence TEXT NOT NULL,
        notes TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS feed (
        id TEXT PRIMARY KEY,
        app_id INTEGER NOT NULL,
        subject TEXT NOT NULL,
        kind TEXT NOT NULL,
        when_text TEXT NOT NULL,
        acct TEXT NOT NULL,
        conf TEXT NOT NULL,
        state TEXT NOT NULL
    );
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connect()
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()


def app_to_dict(row):
    return Application(
        id=row["id"], user_id=row["user_id"], company=row["company"], role=row["role"], status=row["status"],
        applied=row["applied"], updated=row["updated"], account=row["account"],
        **{"from": row["from_email"]},
        subject=row["subject"], snippet=row["snippet"], kind=row["kind"],
        confidence=row["confidence"], notes=row["notes"],
    ).model_dump(by_alias=True)


def feed_to_dict(row):
    return FeedItem(
        id=row["id"], appId=row["app_id"], subject=row["subject"], kind=row["kind"],
        when=row["when_text"], acct=row["acct"], conf=row["conf"], state=row["state"],
    ).model_dump()


def account_to_dict(row):
    return Account(
        email=row["email"], color=row["color"], msgs=row["msgs"], last=row["last"], owner=row["owner"],
    ).model_dump()


init_db()

if __name__ == "__main__":
    print("Initialized " + DB_PATH)
