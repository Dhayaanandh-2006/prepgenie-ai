"""SQLite helpers. Every query in this project uses ? placeholders (no SQL injection)."""
import sqlite3
from contextlib import contextmanager

from flask import g, has_request_context

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,        -- lower case
    password TEXT NOT NULL,            -- only a hash, never the password itself
    is_owner INTEGER NOT NULL,         -- 1 = the admin
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    last_login TEXT,
    logins INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS signups (
    id TEXT PRIMARY KEY,               -- also in the cookie of the browser that started it
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    password TEXT NOT NULL,            -- a hash
    code TEXT NOT NULL,                -- a hash of the 6 digits
    address TEXT NOT NULL,             -- who asked, to stop mass mails
    tries INTEGER NOT NULL DEFAULT 0,
    sent_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS photos (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    data BLOB NOT NULL                 -- a small JPEG
);
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    link_id TEXT NOT NULL UNIQUE,      -- the payment page at Razorpay
    url TEXT NOT NULL,
    amount INTEGER NOT NULL,           -- in paise
    days INTEGER NOT NULL,
    status TEXT NOT NULL,              -- created, paid, expired or cancelled
    created_at INTEGER NOT NULL,       -- seconds, like time.time()
    paid_at INTEGER
);
CREATE TABLE IF NOT EXISTS interviews (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title TEXT NOT NULL,
    questions TEXT NOT NULL,           -- JSON list: question, guide, words, style
    answers TEXT NOT NULL,             -- JSON: {place: {"answer", "feedback"}}
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS tracker (
    user_id INTEGER NOT NULL REFERENCES users(id),
    problem TEXT NOT NULL,             -- its address on leetcode.com
    PRIMARY KEY (user_id, problem)
);
CREATE TABLE IF NOT EXISTS experiences (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    company TEXT NOT NULL,
    role TEXT NOT NULL,
    year INTEGER NOT NULL,
    result TEXT NOT NULL,
    rounds TEXT NOT NULL,
    tips TEXT NOT NULL,
    shown INTEGER NOT NULL,            -- 1 after the admin has read it
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS plans (
    user_id INTEGER PRIMARY KEY REFERENCES users(id),
    setup TEXT NOT NULL,               -- JSON: start, drive, language, hours, company
    done TEXT NOT NULL                 -- JSON list: keys of the finished tasks
);
CREATE TABLE IF NOT EXISTS daily (
    user_id INTEGER NOT NULL REFERENCES users(id),
    day TEXT NOT NULL,                 -- the date in India
    question_ids TEXT NOT NULL,        -- JSON list
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    finished_at TEXT,
    PRIMARY KEY (user_id, day)
);
CREATE TABLE IF NOT EXISTS bookmarks (
    user_id INTEGER NOT NULL REFERENCES users(id),
    question_id INTEGER NOT NULL REFERENCES questions(id),
    PRIMARY KEY (user_id, question_id)
);
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    key TEXT NOT NULL UNIQUE,          -- lower-case name, used to find a saved topic
    explanation TEXT NOT NULL,
    formulas TEXT NOT NULL,            -- JSON list
    key_points TEXT NOT NULL,          -- JSON list
    opened_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY,
    topic_id INTEGER NOT NULL REFERENCES topics(id),
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    facts TEXT NOT NULL                -- JSON list
);
CREATE TABLE IF NOT EXISTS section_info (
    topic_id INTEGER NOT NULL REFERENCES topics(id),
    section TEXT NOT NULL,
    suitable INTEGER NOT NULL,         -- 0 = this section does not fit the topic
    reason TEXT NOT NULL,
    PRIMARY KEY (topic_id, section)
);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY,
    topic_id INTEGER NOT NULL REFERENCES topics(id),
    source_id INTEGER REFERENCES sources(id),
    section TEXT NOT NULL,
    difficulty TEXT NOT NULL,
    question TEXT NOT NULL,
    data TEXT NOT NULL,                -- JSON: options, answer, steps... depends on section
    bookmarked INTEGER NOT NULL DEFAULT 0,   -- old, from before the login. Now: table bookmarks
    reported INTEGER NOT NULL DEFAULT 0,
    report_reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_questions_topic ON questions(topic_id, section);
CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    correct INTEGER NOT NULL,          -- 1 = right, 0 = wrong
    mode TEXT NOT NULL,                -- 'practice' or 'mock'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS mocks (
    id INTEGER PRIMARY KEY,
    question_ids TEXT NOT NULL,        -- JSON list
    minutes INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    submitted_at TEXT
);
CREATE TABLE IF NOT EXISTS api_usage (
    id INTEGER PRIMARY KEY,
    model TEXT NOT NULL,
    purpose TEXT NOT NULL,
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    searches INTEGER NOT NULL,
    cost_usd REAL NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def _me():
    """me() in a query is the id of the person who is logged in."""
    user = g.get("user") if has_request_context() else None
    return user["id"] if user else None


def _may_see(topic_key):
    """may_see(key) in a query is 0 for the topics of the paid Companies section, if this person has not paid."""
    from routes.payments import may_see          # here, because payments.py needs this file first
    return may_see(topic_key)


@contextmanager
def connect():
    """Open the database, save changes if all went well, always close it."""
    db = sqlite3.connect(config.DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row           # lets us write row["name"]
    db.execute("PRAGMA foreign_keys = ON")
    db.create_function("me", 0, _me)
    db.create_function("may_see", 1, _may_see)
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def create_tables():
    with connect() as db:
        db.execute("PRAGMA journal_mode = WAL")   # reading is allowed while a job writes
        db.executescript(SCHEMA)
        for table in ("attempts", "mocks"):       # databases from before the login do not have this column
            if "user_id" not in [column["name"] for column in db.execute(f"PRAGMA table_info({table})")]:
                db.execute(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)")
        for name, kind in (("title", "TEXT"), ("parts", "TEXT"), ("answers", "TEXT"), ("times", "TEXT"), ("score", "REAL")):      # the test report
            if name not in [column["name"] for column in db.execute("PRAGMA table_info(mocks)")]:
                db.execute(f"ALTER TABLE mocks ADD COLUMN {name} {kind}")
        if "setup" not in [column["name"] for column in db.execute("PRAGMA table_info(interviews)")]:
            db.execute("ALTER TABLE interviews ADD COLUMN setup TEXT NOT NULL DEFAULT '{}'")       # JSON: level, training
        if "companies_until" not in [column["name"] for column in db.execute("PRAGMA table_info(users)")]:
            db.execute("ALTER TABLE users ADD COLUMN companies_until REAL")        # the paid Companies section is open until then
        for name in ("username", "phone"):        # other names to log in with, set by set_admin.py
            if name not in [column["name"] for column in db.execute("PRAGMA table_info(users)")]:
                db.execute(f"ALTER TABLE users ADD COLUMN {name} TEXT")
            db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS idx_users_{name} ON users({name})")
        # photo: when the picture was changed, empty without one. The picture itself is in the table photos.
        # seen_until: online until this time. It moves on with every click.
        for name, kind in (("college", "TEXT"), ("branch", "TEXT"), ("batch", "INTEGER"), ("goal", "TEXT"), ("colour", "TEXT"), ("seen_until", "REAL"), ("verified", "INTEGER"), ("photo", "INTEGER")):
            if name not in [column["name"] for column in db.execute("PRAGMA table_info(users)")]:
                db.execute(f"ALTER TABLE users ADD COLUMN {name} {kind}")
        db.execute("CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id, question_id)")
        # Older versions switched these types off when there was no AI. They all work now.
        db.execute("UPDATE section_info SET suitable = 1, reason = '' WHERE reason LIKE 'This type needs an AI.%'")
