import os

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader, select_autoescape

from guests import load_customers  # noqa: F401  (reused later)
from mailer import send_email

load_dotenv()

env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html"]),  # blocks HTML injection from guest names
)


def render_reminder(guest, hotel_name, offer=None):
    template = env.get_template("reminder.html")
    return template.render(
        hotel_name=hotel_name,
        guest_name=guest["name"],
        booking_date=guest["booking_date"],
        booking_time=guest["booking_time"],
        offer=offer,
        reply_to=os.environ["SMTP_USER"],
    )


def plain_text(guest, hotel_name):
    return (
        f"Hi {guest['name']},\n\n"
        f"Reminder: your reservation at {hotel_name} is on "
        f"{guest['booking_date']} at {guest['booking_time']}.\n\n"
        "Reply 'unsubscribe' to stop these emails."
    )


if __name__ == "__main__":
    hotel = os.environ["FROM_NAME"]
    test_to = os.environ["TEST_RECIPIENT"]

    # Take the first sample guest's details, but send ONLY to the test address.
    guest = load_customers("customers.csv")[0]
    html = render_reminder(guest, hotel, offer="Enjoy a complimentary festive dessert with any main course!")

    send_email(test_to, f"Reminder: your booking at {hotel}", plain_text(guest, hotel), html=html)
    print(f"Sample reminder for {guest['name']} sent to {test_to}")
