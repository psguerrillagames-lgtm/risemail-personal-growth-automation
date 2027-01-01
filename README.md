# RiseMail

Personal growth email automation built with Python, the Gmail API (OAuth 2.0), HTML email templates, `pytest`, and GitHub Actions.

RiseMail delivers two focused emails directly to your Gmail inbox:

- **Daily Rise (Every morning at 05:00 AM IST):** One motivational quote, author attribution, a short explanation, and one practical action for the day.
- **Weekly Growth (Every Sunday at 06:00 AM IST):** One personal development lesson with summary, explanation, real-world application, and a seven-day challenge.

---

## Architecture

```text
data/daily_quotes.json ──► quote_manager.py ──┐
                                              ├──► email_templates.py ──► email_sender.py ──► Gmail API
data/weekly_lessons.json ─► lesson_manager.py ┘          ▲                      ▲
                                                         │                      │
templates/*.html ────────────────────────────────────────┘                      │
                                                                                │
data/state.json ◄──── state_store.py ◄──── main.py ◄──── scheduler.py ◄─── config.py
                                              ▲
                                              │
                              .github/workflows/risemail.yml (UTC cron)
```

### Project Structure

```text
risemail-personal-growth-automation/
├── src/risemail/
│   ├── __init__.py          # Package metadata & version
│   ├── config.py            # Environment config, paths, timezone validation
│   ├── content_loader.py    # Shared JSON loader & schema validator
│   ├── state_store.py       # Tracks sent IDs & dates (prevents repeats/duplicates)
│   ├── quote_manager.py     # Daily quote loading & non-repeating selection
│   ├── lesson_manager.py    # Weekly lesson loading & rotation
│   ├── email_templates.py   # Safe HTML + plain-text email renderer
│   ├── email_sender.py      # Gmail API OAuth 2.0 auth & MIME sender
│   ├── scheduler.py         # Asia/Kolkata date helpers & duplicate guards
│   └── main.py              # CLI entry point & logging
├── data/
│   ├── daily_quotes.json    # Daily Rise content
│   └── weekly_lessons.json  # Weekly Growth content
├── templates/
│   ├── daily_email.html     # Daily Rise HTML template
│   └── weekly_email.html    # Weekly Growth HTML template
├── tests/                   # Pytest unit test suite
├── .github/workflows/
│   ├── risemail.yml         # Scheduled email automation
│   └── tests.yml            # CI test runner on push/PR
├── .env.example             # Safe configuration template
├── pyproject.toml           # Package & pytest config
├── requirements.txt         # Minimal Python dependencies
├── CHANGELOG.md
└── LICENSE
```

---

## Local Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install --no-deps -e .
Copy-Item .env.example .env
```

Edit `.env` with your own Gmail address:

```env
RISEMAIL_RECIPIENT=your-email@gmail.com
RISEMAIL_SENDER_NAME=RiseMail
RISEMAIL_TIMEZONE=Asia/Kolkata
RISEMAIL_LOG_LEVEL=INFO
```

### Preview Without Sending (Dry Run)

```powershell
python -m risemail.main --mode daily --dry-run
python -m risemail.main --mode weekly --dry-run
python -m risemail.main --mode auto --dry-run
```

### Run Unit Tests

```powershell
pytest
```

---

## Gmail API & OAuth 2.0 Setup

1. Create a project in [Google Cloud Console](https://console.cloud.google.com/).
2. Enable the **Gmail API**.
3. Configure the **OAuth consent screen** (External → add your own Gmail as a test user).
4. Create an **OAuth client ID** of type **Desktop app**.
5. Download the JSON file and save it as `credentials.json` in the project root *(ignored by `.gitignore`)*.
6. Generate your local OAuth token once:

```powershell
python -m risemail.main --auth
```

This creates `token.json` *(also ignored by `.gitignore`)* using the least-privilege `gmail.send` scope only.

---

## GitHub Actions Deployment

In your GitHub repository go to **Settings → Secrets and variables → Actions** and add:

| Secret Name | Value |
| :--- | :--- |
| `RISEMAIL_RECIPIENT` | Your Gmail address |
| `GMAIL_TOKEN_JSON` | Full JSON contents of your local `token.json` |

### Schedule (UTC → IST)

| Email | GitHub Cron (UTC) | Local Time (`Asia/Kolkata`) |
| :--- | :--- | :--- |
| Daily Rise | `30 23 * * *` | 05:00 AM IST daily |
| Weekly Growth | `30 0 * * 0` | 06:00 AM IST every Sunday |

You can also trigger a test run anytime from **Actions → RiseMail Automation → Run workflow** (leave `dry_run` checked first).

---

## Security Notes

- Never commit `.env`, `credentials.json`, or `token.json`.
- RiseMail requests only `https://www.googleapis.com/auth/gmail.send` (cannot read or delete inbox messages).
- All sensitive values are supplied via `.env` locally and GitHub Secrets in CI.

## Screenshots

| Daily Rise | Weekly Growth |
| :---: | :---: |
| <img src="docs/screenshots/daily_rise.png" alt="RiseMail Daily Rise email preview" width="320" /> | <img src="docs/screenshots/weekly_growth.png" alt="RiseMail Weekly Growth email preview" width="320" /> |

## License

MIT — see [LICENSE](LICENSE).
