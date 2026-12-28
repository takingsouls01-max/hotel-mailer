# Deploying to PythonAnywhere (free tier)

This puts the feedback page online so guests can use the star links, and runs the daily jobs on the server.

**Free-tier facts to plan around** (checked December 2026; PythonAnywhere changes plans, so recheck):

- New free accounts have **no scheduled tasks**. This project works around that with a protected `/cron/<job>` endpoint that a free outside timer calls.
- Free accounts can only reach whitelisted sites. Gmail SMTP (`smtp.gmail.com`) is reported to work; other SMTP providers need a paid plan.
- A free web app **expires after 1 month** unless you press "Run until 1 month from today" on the Web tab.
- 512 MiB disk, one web app, `yourusername.pythonanywhere.com` with HTTPS.

Good enough for a demo or a very small venue. For a paying client, use a paid plan or an always-on server.

## 1. Account and code

1. Sign up at https://www.pythonanywhere.com (Beginner account). Your username becomes your address: `https://USERNAME.pythonanywhere.com`.
2. Open **Consoles → Bash** and run:
   ```
   git clone https://github.com/takingsouls01-max/hotel-mailer.git
   cd hotel-mailer
   python3 -m venv ~/venv          # use the same Python version you pick in step 2
   ~/venv/bin/pip install -r requirements.txt
   cp customers.sample.csv customers.csv
   ```

## 2. Settings file

Still in the console, generate a secret key for the timer and create `.env`:

```
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
nano .env
```

Paste this, filling in your values (Gmail needs a 16-character App Password):

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_sending_address@gmail.com
SMTP_PASS=your_app_password
FROM_NAME=Your Hotel Name
TEST_RECIPIENT=you@example.com
BASE_URL=https://USERNAME.pythonanywhere.com
MAILER_MODE=dry
CRON_KEY=the_long_random_string_you_just_generated
```

Keep `MAILER_MODE=dry` until everything is tested.

## 3. Web app

1. **Web** tab → **Add a new web app** → **Manual configuration** → pick the same Python version as your venv.
2. **Virtualenv** box: `/home/USERNAME/venv`
3. Click the **WSGI configuration file** link, delete its contents, and paste:
   ```python
   import sys
   path = "/home/USERNAME/hotel-mailer"
   if path not in sys.path:
       sys.path.insert(0, path)
   from feedback_app import app as application
   ```
4. Press the green **Reload** button.
5. Visit `https://USERNAME.pythonanywhere.com/` . You should see "Your Hotel Name feedback service".

## 4. Free timers (replace Task Scheduler)

At https://cron-job.org (free) create two jobs. For each, open **Advanced** and set the request method to **POST** and add one header:

| | Job 1 | Job 2 |
|---|---|---|
| URL | `https://USERNAME.pythonanywhere.com/cron/reminders` | `https://USERNAME.pythonanywhere.com/cron/feedback` |
| Schedule | every day 09:00 | every day 21:00 |
| Header | `X-Cron-Key: <your CRON_KEY>` | `X-Cron-Key: <your CRON_KEY>` |

Set the job's timezone to the venue's timezone. The response body shows what the job did, and the same text is saved in `~/hotel-mailer/logs/mailer.log`.

(GitHub Actions with a `schedule:` trigger and `curl -X POST -H "X-Cron-Key: ${{ secrets.CRON_KEY }}"` works too, but its start times can drift by many minutes.)

## 5. Go live safely

1. With `MAILER_MODE=dry`, run a timer job once ("Run now" on cron-job.org) and read the response. It should list who *would* be emailed.
2. Set `MAILER_MODE=test`, reload, run it again. Emails arrive at `TEST_RECIPIENT`. Click a star in one and confirm the thank-you page appears.
3. Only when a real client has agreed and guests have consented, set `MAILER_MODE=live` and reload.

## Things to know

- **Guest data lives on a third-party server** once real bookings are uploaded. The venue needs to be told this, and guests need to have consented to emails.
- **The server clock is UTC.** "Tomorrow" is calculated from the server date, which matches local dates for 09:00 and 21:00 in most of Asia and Europe. Check this before using far-west timezones.
- **Run time is limited.** A web request has a time limit and each email takes about a second, so this suits venues sending tens of emails a day, not thousands.
- **Updating the guest list** means editing `customers.csv` in the PythonAnywhere Files tab. An admin page for this is a planned improvement.
- **Updating the code:** `cd ~/hotel-mailer && git pull`, then Reload on the Web tab.
