"""Absolute paths, so the code works no matter which folder it is started from
(Task Scheduler, a web server, or a terminal)."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
CUSTOMERS_PATH = os.environ.get("CUSTOMERS_FILE") or os.path.join(BASE_DIR, "customers.csv")
LOG_DIR = os.path.join(BASE_DIR, "logs")
