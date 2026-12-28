"""Runs the two daily jobs and logs the result. Used by scheduled.py (Task Scheduler)
and by the /cron/<job> web endpoint (hosted version)."""
import contextlib
import io
import os
import threading
import traceback
from datetime import datetime

from paths import LOG_DIR

MODE_FLAGS = {"dry": [], "test": ["--send-test"], "live": ["--live"]}
JOB_NAMES = ("reminders", "feedback")

# Only one job at a time: stops two overlapping triggers from double-sending,
# and makes the stdout capture below safe.
_lock = threading.Lock()


def _job_function(job):
    # Imported lazily so the rating page still works if the email settings are incomplete.
    if job == "reminders":
        from run_daily import main
    elif job == "feedback":
        from send_feedback import main
    else:
        raise ValueError(f"unknown job {job!r}")
    return main


def run_job(job, mode=None):
    """Returns (ok, mode, output_text). Mode defaults to MAILER_MODE (dry if unset)."""
    mode = (mode or os.environ.get("MAILER_MODE", "dry")).strip().lower()
    if mode not in MODE_FLAGS:
        return False, mode, f"MAILER_MODE must be one of {list(MODE_FLAGS)}, got {mode!r}\n"

    buf = io.StringIO()
    ok = True
    with _lock:
        with contextlib.redirect_stdout(buf):
            try:
                _job_function(job)(MODE_FLAGS[mode])
            except SystemExit as exc:
                ok = exc.code in (None, 0)
            except Exception:
                ok = False
                buf.write("\n" + traceback.format_exc())
    text = buf.getvalue()

    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, "mailer.log"), "a", encoding="utf-8") as log:
            log.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} job={job} mode={mode} ok={ok} ===\n{text}")
    except OSError:
        pass  # a read-only disk must not break the job itself
    return ok, mode, text
