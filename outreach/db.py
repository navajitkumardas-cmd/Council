"""SQLite storage for outreach state."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "outreach.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (
    email           TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    company         TEXT,
    role            TEXT,
    custom_note     TEXT,
    sent_at         TEXT,
    gmail_thread_id TEXT,
    gmail_message_id TEXT,
    status          TEXT NOT NULL DEFAULT 'pending',
    reply_at        TEXT,
    reply_category  TEXT,
    reply_summary   TEXT,
    followup_count  INTEGER NOT NULL DEFAULT 0,
    last_followup_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_status ON contacts(status);
CREATE INDEX IF NOT EXISTS idx_sent_at ON contacts(sent_at);
"""


@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init():
    with connect() as conn:
        conn.executescript(SCHEMA)


def upsert_contact(row: dict):
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO contacts (email, name, company, role, custom_note)
            VALUES (:email, :name, :company, :role, :custom_note)
            ON CONFLICT(email) DO UPDATE SET
                name = excluded.name,
                company = excluded.company,
                role = excluded.role,
                custom_note = excluded.custom_note
            """,
            row,
        )


def mark_sent(email: str, thread_id: str, message_id: str, sent_at: str):
    with connect() as conn:
        conn.execute(
            """
            UPDATE contacts
               SET sent_at = ?, gmail_thread_id = ?, gmail_message_id = ?, status = 'sent'
             WHERE email = ?
            """,
            (sent_at, thread_id, message_id, email),
        )


def mark_replied(email: str, reply_at: str, category: str, summary: str):
    with connect() as conn:
        conn.execute(
            """
            UPDATE contacts
               SET status = 'replied', reply_at = ?, reply_category = ?, reply_summary = ?
             WHERE email = ?
            """,
            (reply_at, category, summary, email),
        )


def mark_followup(email: str, sent_at: str):
    with connect() as conn:
        conn.execute(
            """
            UPDATE contacts
               SET followup_count = followup_count + 1,
                   last_followup_at = ?
             WHERE email = ?
            """,
            (sent_at, email),
        )


def pending() -> list[sqlite3.Row]:
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM contacts WHERE status = 'pending' ORDER BY email"
        ).fetchall()


def awaiting_reply() -> list[sqlite3.Row]:
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM contacts WHERE status = 'sent' ORDER BY sent_at"
        ).fetchall()


def needing_followup(days: int, max_followups: int) -> list[sqlite3.Row]:
    with connect() as conn:
        return conn.execute(
            """
            SELECT * FROM contacts
             WHERE status = 'sent'
               AND followup_count < ?
               AND COALESCE(last_followup_at, sent_at) <= datetime('now', ?)
             ORDER BY sent_at
            """,
            (max_followups, f"-{days} days"),
        ).fetchall()


def all_contacts() -> list[sqlite3.Row]:
    with connect() as conn:
        return conn.execute("SELECT * FROM contacts ORDER BY sent_at DESC NULLS LAST").fetchall()
