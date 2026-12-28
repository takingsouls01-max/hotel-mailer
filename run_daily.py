"""Daily reminder runner.

Modes (safe by default):
  python run_daily.py              dry run: prints what WOULD be sent, sends nothing
  python run_daily.py --send-test  sends every reminder to TEST_RECIPIENT only
  python run_daily.py --live       sends to the REAL guest addresses

Add --today YYYY-MM-DD to pretend today is another date (for testing).
"""
import argparse
import os
import sqlite3
from datetime import date, datetime, timedelta

from dotenv import load_dotenv

from feedback_db import DB_PATH  # one database file shared with the feedback feature
from guests import load_customers
from mailer import send_email
from messages import plain_text, render_reminder

load_dotenv()

OFFER = "Enjoy a complimentary festive dessert with any main course!"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sent_log (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            email         TEXT NOT NULL,
            booking_date  TEXT NOT NULL,
            kind          TEXT NOT NULL,
            mode          TEXT NOT NULL,      -- 'test' or 'live'
            status        TEXT NOT NULL,      -- 'sent' or 'failed'
            error         TEXT,
            sent_at       TEXT NOT NULL,
            UNIQUE (email, booking_date, kind, mode, status)
        )
        """
    )
    conn.commit()
    return conn


def already_sent(conn, email, booking_date, kind, mode):
    row = conn.execute(
        "SELECT 1 FROM sent_log WHERE email=? AND booking_date=? AND kind=? AND mode=? AND status='sent'",
        (email, booking_date, kind, mode),
    ).fetchone()
    return row is not None


def log(conn, email, booking_date, kind, mode, status, error=None):
    conn.execute(
        "INSERT OR REPLACE INTO sent_log (email, booking_date, kind, mode, status, error, sent_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (email, booking_date, kind, mode, status, error, datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Send tomorrow's booking reminders.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--send-test", action="store_true", help="send everything to TEST_RECIPIENT only")
    group.add_argument("--live", action="store_true", help="send to real guest addresses")
    parser.add_argument("--today", help="pretend today is YYYY-MM-DD")
    args = parser.parse_args(argv)

    mode = "live" if args.live else "test" if args.send_test else "dry"
    today = date.fromisoformat(args.today) if args.today else date.today()
    tomorrow = (today + timedelta(days=1)).isoformat()
    hotel = os.environ["FROM_NAME"]
    test_to = os.environ["TEST_RECIPIENT"]

    conn = init_db()
    sent = skipped = failed = 0
    print(f"[{mode.upper()}] Reminders for {tomorrow}\n")

    for guest in load_customers():
        name, email = guest["name"], guest["email"]

        if guest["opted_in"] != "yes":
            print(f"  skip   {name}: no consent")
            skipped += 1
            continue
        if guest["booking_date"] != tomorrow:
            continue  # not booked tomorrow, nothing to say
        if mode != "dry" and already_sent(conn, email, tomorrow, "reminder", mode):
            print(f"  skip   {name}: already sent")
            skipped += 1
            continue

        if mode == "dry":
            print(f"  would  email {name} <{email}> ({guest['booking_time']})")
            continue

        recipient = email if mode == "live" else test_to
        subject = f"Reminder: your booking at {hotel}"
        if mode == "test":
            subject = f"[TEST for {name}] " + subject

        try:
            html = render_reminder(guest, hotel, offer=OFFER)
            send_email(recipient, subject, plain_text(guest, hotel), html=html)
            log(conn, email, tomorrow, "reminder", mode, "sent")
            print(f"  sent   {name} -> {recipient}")
            sent += 1
        except Exception as exc:  # one bad send must not stop the rest
            log(conn, email, tomorrow, "reminder", mode, "failed", str(exc))
            print(f"  FAILED {name}: {exc}")
            failed += 1

    print(f"\nDone. sent={sent} skipped={skipped} failed={failed}")


if __name__ == "__main__":
    main()
