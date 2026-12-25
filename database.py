"""SQLite helpers. Every query in this project uses ? placeholders (no SQL injection)."""
import sqlite3
from contextlib import contextmanager

import config

SCHEMA = """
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
    bookmarked INTEGER NOT NULL DEFAULT 0,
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


@contextmanager
def connect():
    """Open the database, save changes if all went well, always close it."""
    db = sqlite3.connect(config.DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row           # lets us write row["name"]
    db.execute("PRAGMA foreign_keys = ON")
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
        # Older versions switched these types off when there was no AI. They all work now.
        db.execute("UPDATE section_info SET suitable = 1, reason = '' WHERE reason LIKE 'This type needs an AI.%'")
