"""Small web page guests land on when they click a star in the feedback email.

Run:  python feedback_app.py     (then open http://localhost:5000)

The rating is only saved when the guest presses Submit (a POST). Opening the link
alone (a GET) saves nothing, so email security scanners that "click" every link
in a message can't create fake ratings.
"""
import hmac
import os

from dotenv import load_dotenv
from flask import Flask, Response, abort, render_template, request

import feedback_db as db
from paths import BASE_DIR

load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)
HOTEL = os.environ.get("FROM_NAME", "Our Hotel")


def load_or_404(token):
    conn = db.get_conn()
    row = db.get_request(conn, token)
    if row is None:
        abort(404)
    return conn, row


@app.route("/f/<token>", methods=["GET", "POST"])
def feedback_form(token):
    conn, row = load_or_404(token)

    if row["rating"] is not None:
        return render_template("feedback_done.html", hotel=HOTEL, name=row["name"], rating=row["rating"], already=True)

    if request.method == "POST":
        try:
            rating = int(request.form.get("rating", ""))
        except ValueError:
            rating = 0
        if rating not in (1, 2, 3, 4, 5):
            abort(400)
        comment = request.form.get("comment", "").strip()[:1000]
        db.save_feedback(conn, token, rating, comment)
        return render_template("feedback_done.html", hotel=HOTEL, name=row["name"], rating=rating, already=False)

    try:
        preselected = int(request.args.get("r", "5"))
    except ValueError:
        preselected = 5
    if preselected not in (1, 2, 3, 4, 5):
        preselected = 5
    return render_template("feedback_form.html", hotel=HOTEL, name=row["name"], selected=preselected)


@app.get("/")
def home():
    return f"{HOTEL} feedback service", 200


@app.post("/cron/<job>")
def cron(job):
    """Lets a free outside timer (cron-job.org, GitHub Actions) trigger the daily jobs
    on hosts with no scheduler. Needs the header  X-Cron-Key: <CRON_KEY from .env>."""
    expected = os.environ.get("CRON_KEY", "")
    if not expected:
        abort(404)  # not configured, so the endpoint does not exist
    supplied = request.headers.get("X-Cron-Key", "")
    if not hmac.compare_digest(supplied.encode(), expected.encode()):
        abort(403)

    import jobs  # lazy: the rating page must keep working without email settings

    if job not in jobs.JOB_NAMES:
        abort(404)
    ok, mode, text = jobs.run_job(job)
    return Response(text, status=200 if ok else 500, mimetype="text/plain")


@app.errorhandler(404)
def not_found(_):
    return render_template("feedback_done.html", hotel=HOTEL, name="", rating=None, already=False, missing=True), 404


if __name__ == "__main__":
    # debug=False: the debugger lets anyone who can reach the page run code.
    app.run(host="127.0.0.1", port=5000, debug=False)
