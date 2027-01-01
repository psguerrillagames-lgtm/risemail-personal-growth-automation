# RiseMail

Personal growth email automation written in Python.

RiseMail sends two types of emails to your own Gmail inbox:

- **Daily Rise (every morning):** One motivational quote with author attribution, a short explanation, and one practical action for the day.
- **Weekly Growth (every Sunday):** One personal development lesson with explanation, real-world application, and a seven-day challenge.

## Planned Tech Stack

- Python 3
- Gmail API with OAuth 2.0
- JSON content storage
- HTML email templates
- GitHub Actions for scheduling (`Asia/Kolkata` timezone)
- `pytest` for unit testing
- Python `logging` for monitoring

## Project Structure

```text
risemail-personal-growth-automation/
├── src/risemail/        # Core Python package
├── data/                # Daily quotes and weekly lessons (JSON)
├── templates/           # HTML email templates
├── tests/               # Unit tests (pytest)
├── .github/workflows/   # GitHub Actions automation
├── .env.example         # Example configuration (no secrets)
├── .gitignore
├── requirements.txt
├── CHANGELOG.md
└── LICENSE
```

## Setup

*Setup and Gmail OAuth 2.0 instructions will be added as each phase is completed.*

## Security

Never commit `.env`, `credentials.json`, or `token.json` to Git. All secrets are managed via environment variables locally and GitHub Secrets in CI.
