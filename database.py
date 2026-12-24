"""SQLite persistence for local study sessions."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "devtracker.db"

CREATE_SESSIONS_TABLE = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    topic TEXT NOT NULL,
    minutes INTEGER NOT NULL,
    mode TEXT NOT NULL DEFAULT 'free',
    notes TEXT NOT NULL DEFAULT ''
)
"""


def get_connection(db_path=None):
    """Open a SQLite connection with dict-like rows."""
    connection = sqlite3.connect(db_path or DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path=None):
    """Create the sessions table if it does not exist."""
    with get_connection(db_path) as connection:
        connection.execute(CREATE_SESSIONS_TABLE)
        connection.commit()


def insert_session(session_date, topic, minutes, mode="free", notes="", db_path=None):
    """Store one study session. ``session_date`` must be local AAAA-MM-DD."""
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO sessions (date, topic, minutes, mode, notes) VALUES (?, ?, ?, ?, ?)",
            (session_date, topic, minutes, mode, notes or ""),
        )
        connection.commit()
        return cursor.lastrowid


def list_sessions(db_path=None):
    """Return all sessions as dicts ordered by local date."""
    with get_connection(db_path) as connection:
        rows = connection.execute(
            "SELECT id, date, topic, minutes, mode, notes FROM sessions ORDER BY date ASC, id ASC"
        ).fetchall()
        return [dict(row) for row in rows]


init_db()
