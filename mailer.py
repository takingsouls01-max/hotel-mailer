import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()  # reads the .env file into environment variables

SMTP_HOST = os.environ["SMTP_HOST"]
SMTP_PORT = int(os.environ["SMTP_PORT"])
SMTP_USER = os.environ["SMTP_USER"]
SMTP_PASS = os.environ["SMTP_PASS"]
FROM_NAME = os.environ["FROM_NAME"]


def send_email(to, subject, body, html=None):
    msg = EmailMessage()
    msg["From"] = f"{FROM_NAME} <{SMTP_USER}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)  # plain-text fallback
    if html:
        msg.add_alternative(html, subtype="html")  # pretty version

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)


if __name__ == "__main__":
    # Only ever sends to YOUR address while testing.
    to = os.environ["TEST_RECIPIENT"]
    send_email(
        to,
        "Test: hotel-mailer works",
        "Hi! If you can read this, step 2 is working.",
    )
    print(f"Test email sent to {to}")
