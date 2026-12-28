"""Entry point for Windows Task Scheduler (or cron on Linux).

  python scheduled.py reminders    -> run_daily.py     (morning)
  python scheduled.py feedback     -> send_feedback.py (evening)

The mode comes from MAILER_MODE in .env:
  dry   prints only (default and safest)
  test  sends everything to TEST_RECIPIENT
  live  sends to real guests
Output is appended to logs/mailer.log so you can see what happened.
"""
import sys

from dotenv import load_dotenv

from jobs import JOB_NAMES, run_job

load_dotenv()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in JOB_NAMES:
        sys.exit(f"usage: python scheduled.py {{{'|'.join(JOB_NAMES)}}}")
    ok, mode, text = run_job(sys.argv[1])
    print(text, end="")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
