import csv
from datetime import date, timedelta

from paths import CUSTOMERS_PATH


def load_customers(path=None):
    with open(path or CUSTOMERS_PATH, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    customers = load_customers()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    print(f"Reminders for {tomorrow}:\n")

    for c in customers:
        if c["opted_in"] != "yes":
            print(f"Skipping {c['name']} (no consent)")
        elif c["booking_date"] == tomorrow:
            print(f"Would email {c['name']} <{c['email']}> about {c['booking_date']} at {c['booking_time']}")
        else:
            print(f"Not tomorrow: {c['name']} ({c['booking_date']})")
