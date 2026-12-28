"""Entry point for Windows Task Scheduler.

  python scheduled.py reminders    -> run_daily.py     (morning)
  python scheduled.py feedback     -> send_feedback.py (evening)

The mode comes from MAILER_MODE in .env:
  dry   prints only (default and safest)
  test  sends everything to TEST_RECIPIENT
  live  sends to real guests
Output is appended to logs/mailer.log so you can see what happened.
"""
import os
import subprocess
import sys
from datetime import datetime

from dotenv import load_dotenv

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)  # scripts use relative paths (customers.csv, templates/)
load_dotenv()

JOBS = {"reminders": "run_daily.py", "feedback": "send_feedback.py"}
MODE_FLAGS = {"dry": [], "test": ["--send-test"], "live": ["--live"]}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in JOBS:
        sys.exit(f"usage: python scheduled.py {{{'|'.join(JOBS)}}}")
    job = sys.argv[1]
    mode = os.environ.get("MAILER_MODE", "dry").strip().lower()
    if mode not in MODE_FLAGS:
        sys.exit(f"MAILER_MODE must be one of {list(MODE_FLAGS)}, got {mode!r}")

    result = subprocess.run(
        [sys.executable, JOBS[job], *MODE_FLAGS[mode]],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )

    os.makedirs("logs", exist_ok=True)
    with open(os.path.join("logs", "mailer.log"), "a", encoding="utf-8") as log:
        log.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} job={job} mode={mode} exit={result.returncode} ===\n")
        log.write(result.stdout)
        if result.stderr:
            log.write("--- errors ---\n" + result.stderr)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
