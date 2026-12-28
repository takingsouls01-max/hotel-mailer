"""Database helpers for the feedback feature (same mailer.db file as the send log)."""
import os
import secrets
import sqlite3
from datetime import datetime

# MAILER_DB lets tests use a throwaway database instead of the real one.
DB_PATH = os.environ.get("MAILER_DB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "mailer.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS feedback (
            token         TEXT PRIMARY KEY,   -- random, unguessable, goes in the email link
            email         TEXT NOT NULL,
            name          TEXT NOT NULL,
            booking_date  TEXT NOT NULL,
            mode          TEXT NOT NULL,      -- 'test' or 'live'
            created_at    TEXT NOT NULL,
            rating        INTEGER,            -- NULL until the guest submits
            comment       TEXT,
            submitted_at  TEXT
        )
        """
    )
    conn.commit()
    return conn


def now():
    return datetime.now().isoformat(timespec="seconds")


def request_exists(conn, email, booking_date, mode):
    row = conn.execute(
        "SELECT 1 FROM feedback WHERE email=? AND booking_date=? AND mode=?",
        (email, booking_date, mode),
    ).fetchone()
    return row is not None


def create_request(conn, guest, mode):
    token = secrets.token_urlsafe(16)
    conn.execute(
        "INSERT INTO feedback (token, email, name, booking_date, mode, created_at) VALUES (?,?,?,?,?,?)",
        (token, guest["email"], guest["name"], guest["booking_date"], mode, now()),
    )
    conn.commit()
    return token


def delete_request(conn, token):
    """Used if the email failed to send, so the guest can be retried."""
    conn.execute("DELETE FROM feedback WHERE token=? AND rating IS NULL", (token,))
    conn.commit()


def get_request(conn, token):
    return conn.execute("SELECT * FROM feedback WHERE token=?", (token,)).fetchone()


def save_feedback(conn, token, rating, comment):
    """Saves only once per token, so a guest can't submit twice. Returns True if saved."""
    cur = conn.execute(
        "UPDATE feedback SET rating=?, comment=?, submitted_at=? WHERE token=? AND rating IS NULL",
        (rating, comment, now(), token),
    )
    conn.commit()
    return cur.rowcount == 1
