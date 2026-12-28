# Hotel Mailer

Automated guest emails for hotels and restaurants, written in Python.

- **Booking reminders:** the morning before a reservation, each guest gets a branded HTML email.
- **Feedback requests:** after the visit, guests rate their stay with one click on a 1-5 star email. A small web page records the rating and an optional comment.
- **Owner report:** average rating, star breakdown, latest comments, and low ratings that need a follow-up.
- **Scheduling:** runs by itself every day through Windows Task Scheduler.

Built as a freelancing portfolio project. The email theme is Christmas; the template is a single HTML file and is easy to restyle.

## How it works

```
customers.csv â”€â”€> run_daily.py â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€> reminder email â”€â”€> guest
              â””â”€> send_feedback.py â”€â”€â”€â”€â”€â”€> feedback email â”€â”€> guest
                         â”‚                                        â”‚ clicks a star
                         â–¼                                        â–¼
                    mailer.db  <â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ feedback_app.py (Flask page)
                         â”‚
                         â–¼
                     report.py  â”€â”€> owner summary
```

| File | Purpose |
|---|---|
| `guests.py` | Reads the guest CSV |
| `mailer.py` | Sends email over SMTP (HTML plus plain-text fallback) |
| `messages.py` | Renders the reminder email from `templates/` |
| `run_daily.py` | Sends reminders for tomorrow's bookings |
| `send_feedback.py` | Sends one-time feedback requests for today's visits |
| `feedback_app.py`, `feedback_db.py` | Rating page and its database layer |
| `report.py` | Owner summary |
| `scheduled.py`, `jobs.py` | Daily-job entry point for Task Scheduler/cron, and the shared runner that also backs the hosted `/cron/<job>` endpoint; logs to `logs/mailer.log` |

## Setup

Requires Python 3.10+.

```
pip install -r requirements.txt
copy .env.example .env
copy customers.sample.csv customers.csv
```

Then edit `.env`. For Gmail, turn on 2-Step Verification and create an **App Password** at https://myaccount.google.com/apppasswords. Your normal password will not work. For production use, a service such as Brevo or Amazon SES is a better fit than Gmail.

`customers.csv` columns: `name,email,booking_date,booking_time,opted_in` (dates as `YYYY-MM-DD`; only rows with `opted_in=yes` are ever emailed).

## Usage

Every sender has three modes. **Dry run is the default**, so nothing is sent by accident.

```
python run_daily.py              # dry run: print what would be sent
python run_daily.py --send-test  # send everything to TEST_RECIPIENT only
python run_daily.py --live       # send to the real guest addresses

python send_feedback.py [--send-test | --live]
python feedback_app.py           # start the rating page on http://localhost:5000
python report.py [--all]         # owner summary (--all includes test rows)
```

Add `--today 2026-12-29` to either sender to pretend it is another date.

### Daily automation (Windows)

`scheduled.py reminders` and `scheduled.py feedback` read `MAILER_MODE` (`dry`, `test` or `live`) from `.env` and append their output to `logs/mailer.log`. Register them with Task Scheduler, for example 09:00 for reminders and 21:00 for feedback.

## Design notes

- **Consent first.** Guests without `opted_in=yes` are skipped, and every email carries an unsubscribe line.
- **No duplicate emails.** Every send is recorded in SQLite and checked before the next one, so running the job twice is harmless.
- **One failure never stops the batch.** Errors are logged per guest and the run continues.
- **Scanner-safe feedback links.** Email security tools open every link in a message. Opening a star link only shows a form; the rating is saved on submit (POST), so scanners cannot create fake ratings. Each link has an unguessable token and accepts one answer.
- **Escaped output.** Guest names are HTML-escaped in templates, and the Flask debugger is off.
- **Secrets stay out of git.** `.env`, the database, logs and real guest data are all ignored.

## Limitations and next steps

- Locally the feedback page runs on `localhost`, so real guests cannot reach it. See [DEPLOY.md](DEPLOY.md) for hosting it on PythonAnywhere's free tier, where a protected `/cron/<job>` endpoint replaces the scheduler.
- Planned: a weekly offers campaign with a one-click unsubscribe link, and a small admin page so owners can add guests without editing a CSV.

## Tech

Python, Flask, Jinja2, SQLite, smtplib, python-dotenv.
