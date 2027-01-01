# Changelog

All notable changes to RiseMail will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2027-01-02

### Added
- Repository structure using the `src/risemail/` package layout.
- `.gitignore` protecting `.env`, `credentials.json`, `token.json`, virtual environments, caches, and logs.
- Configuration loader (`config.py`) with `Asia/Kolkata` timezone validation and `pyproject.toml`.
- Shared JSON content loader and validator (`content_loader.py`).
- Starter datasets: `data/daily_quotes.json` (10 quotes) and `data/weekly_lessons.json` (4 lessons with 7-day challenges).
- Delivery state store (`state_store.py`) to avoid content repetition and duplicate sends.
- Daily quote selector (`quote_manager.py`) and weekly lesson selector (`lesson_manager.py`).
- HTML and plain-text email templates and renderer (`daily_email.html`, `weekly_email.html`, `email_templates.py`).
- Gmail API OAuth 2.0 integration (`email_sender.py`) with least-privilege `gmail.send` scope and GitHub Secret support.
- Timezone-aware scheduler (`scheduler.py`) and CLI entry point (`main.py`) with `--mode`, `--dry-run`, `--force`, and `--auth`.
- GitHub Actions workflows for scheduled automation (`risemail.yml`) and CI testing (`tests.yml`).
- Pytest unit test suite covering config, content managers, state store, templates, sender, scheduler, and CLI.
- Full documentation in `README.md` with architecture diagram, OAuth 2.0 setup, and GitHub Secrets checklist.
