"""Sends a one-time feedback request to guests whose booking date is TODAY.

Run it in the evening, after their visit. Same safe modes as run_daily.py:
  python send_feedback.py              dry run (prints only)
  python send_feedback.py --send-test  sends to TEST_RECIPIENT only
  python send_feedback.py --live       sends to the real guest addresses
Add --today YYYY-MM-DD to pretend today is another date.
"""
import argparse
import os
from datetime import date

from dotenv import load_dotenv

import feedback_db as db
from guests import load_customers
from mailer import send_email
from messages import env

load_dotenv()


def render_feedback_email(guest, hotel, token, base_url):
    return env.get_template("feedback_email.html").render(
        hotel_name=hotel,
        guest_name=guest["name"],
        booking_date=guest["booking_date"],
        token=token,
        base_url=base_url.rstrip("/"),
    )


def main():
    parser = argparse.ArgumentParser(description="Send feedback requests.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--send-test", action="store_true")
    group.add_argument("--live", action="store_true")
    parser.add_argument("--today", help="pretend today is YYYY-MM-DD")
    args = parser.parse_args()

    mode = "live" if args.live else "test" if args.send_test else "dry"
    today = (date.fromisoformat(args.today) if args.today else date.today()).isoformat()
    hotel = os.environ["FROM_NAME"]
    test_to = os.environ["TEST_RECIPIENT"]
    base_url = os.environ.get("BASE_URL", "http://localhost:5000")

    conn = db.get_conn()
    sent = skipped = failed = 0
    print(f"[{mode.upper()}] Feedback requests for visits on {today}\n")

    for guest in load_customers("customers.csv"):
        name, email = guest["name"], guest["email"]
        if guest["opted_in"] != "yes":
            print(f"  skip   {name}: no consent")
            skipped += 1
            continue
        if guest["booking_date"] != today:
            continue
        if mode != "dry" and db.request_exists(conn, email, today, mode):
            print(f"  skip   {name}: already asked")
            skipped += 1
            continue
        if mode == "dry":
            print(f"  would  ask {name} <{email}>")
            continue

        recipient = email if mode == "live" else test_to
        subject = f"How was your visit to {hotel}?"
        if mode == "test":
            subject = f"[TEST for {name}] " + subject

        token = db.create_request(conn, guest, mode)
        try:
            html = render_feedback_email(guest, hotel, token, base_url)
            text = (
                f"Hi {name},\n\nThank you for visiting {hotel}. "
                f"Tell us how it went: {base_url.rstrip('/')}/f/{token}\n\n"
                "Reply 'unsubscribe' to stop these emails."
            )
            send_email(recipient, subject, text, html=html)
            print(f"  sent   {name} -> {recipient}")
            sent += 1
        except Exception as exc:
            db.delete_request(conn, token)  # allow a retry next run
            print(f"  FAILED {name}: {exc}")
            failed += 1

    print(f"\nDone. sent={sent} skipped={skipped} failed={failed}")


if __name__ == "__main__":
    main()
