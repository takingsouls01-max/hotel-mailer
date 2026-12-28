import csv
from datetime import date, timedelta


def load_customers(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    customers = load_customers("customers.csv")
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    print(f"Reminders for {tomorrow}:\n")

    for c in customers:
        if c["opted_in"] != "yes":
            print(f"Skipping {c['name']} (no consent)")
        elif c["booking_date"] == tomorrow:
            print(f"Would email {c['name']} <{c['email']}> about {c['booking_date']} at {c['booking_time']}")
        else:
            print(f"Not tomorrow: {c['name']} ({c['booking_date']})")
