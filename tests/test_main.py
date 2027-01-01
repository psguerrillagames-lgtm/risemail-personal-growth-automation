"""Unit tests for RiseMail CLI execution and dry-run mode."""

from datetime import datetime, timezone
from pathlib import Path

from risemail.config import Config
from risemail.main import main, run_daily
from risemail.state_store import DeliveryState

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _make_config(tmp_path: Path) -> Config:
    return Config(
        recipient_email="user@example.com",
        sender_name="RiseMail",
        timezone_name="Asia/Kolkata",
        log_level="INFO",
        daily_quotes_path=PROJECT_ROOT / "data" / "daily_quotes.json",
        weekly_lessons_path=PROJECT_ROOT / "data" / "weekly_lessons.json",
        daily_template_path=PROJECT_ROOT / "templates" / "daily_email.html",
        weekly_template_path=PROJECT_ROOT / "templates" / "weekly_email.html",
        credentials_path=tmp_path / "credentials.json",
        token_path=tmp_path / "token.json",
        state_path=tmp_path / "state.json",
    )


def test_main_dry_run_auto_succeeds() -> None:
    sunday_ist_as_utc = datetime(2027, 1, 3, 2, 0, tzinfo=timezone.utc)

    exit_code = main(["--mode", "auto", "--dry-run"], now=sunday_ist_as_utc)

    assert exit_code == 0


def test_run_daily_skips_duplicate_without_force(tmp_path: Path) -> None:
    config = _make_config(tmp_path)
    state = DeliveryState(last_daily_date="2027-01-03")

    sent = run_daily(
        config=config,
        state=state,
        date_str="2027-01-03",
        date_label="Sunday, Jan 03, 2027",
        dry_run=True,
        force=False,
    )

    assert sent is False
