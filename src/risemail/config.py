"""Configuration loading and path management for RiseMail."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv

DEFAULT_TIMEZONE = "Asia/Kolkata"
DEFAULT_SENDER_NAME = "RiseMail"
DEFAULT_LOG_LEVEL = "INFO"

# Project root is two levels above src/risemail/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
TEMPLATES_DIR = PROJECT_ROOT / "templates"


@dataclass(frozen=True)
class Config:
    """Runtime settings for RiseMail."""

    recipient_email: str
    sender_name: str
    timezone_name: str
    log_level: str
    daily_quotes_path: Path
    weekly_lessons_path: Path
    daily_template_path: Path
    weekly_template_path: Path
    credentials_path: Path
    token_path: Path
    state_path: Path

    @property
    def timezone(self) -> ZoneInfo:
        """Return the configured ZoneInfo timezone object."""
        return ZoneInfo(self.timezone_name)


def validate_timezone(timezone_name: str) -> str:
    """Verify that the given timezone string is a valid IANA timezone."""
    try:
        ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"Invalid timezone '{timezone_name}'. Use a valid IANA name such as 'Asia/Kolkata'."
        ) from exc
    return timezone_name


def load_config(env_file: Path | None = None, require_recipient: bool = False) -> Config:
    """Load configuration from environment variables and optional .env file."""
    load_dotenv(dotenv_path=env_file or (PROJECT_ROOT / ".env"), override=False)

    recipient_email = os.getenv("RISEMAIL_RECIPIENT", "").strip()
    if require_recipient and not recipient_email:
        raise ValueError(
            "RISEMAIL_RECIPIENT is not set. Add it to your .env file or environment variables."
        )

    sender_name = os.getenv("RISEMAIL_SENDER_NAME", DEFAULT_SENDER_NAME).strip() or DEFAULT_SENDER_NAME
    timezone_name = validate_timezone(
        os.getenv("RISEMAIL_TIMEZONE", DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    )
    log_level = os.getenv("RISEMAIL_LOG_LEVEL", DEFAULT_LOG_LEVEL).strip().upper() or DEFAULT_LOG_LEVEL

    return Config(
        recipient_email=recipient_email,
        sender_name=sender_name,
        timezone_name=timezone_name,
        log_level=log_level,
        daily_quotes_path=DATA_DIR / "daily_quotes.json",
        weekly_lessons_path=DATA_DIR / "weekly_lessons.json",
        daily_template_path=TEMPLATES_DIR / "daily_email.html",
        weekly_template_path=TEMPLATES_DIR / "weekly_email.html",
        credentials_path=PROJECT_ROOT / "credentials.json",
        token_path=PROJECT_ROOT / "token.json",
        state_path=DATA_DIR / "state.json",
    )
