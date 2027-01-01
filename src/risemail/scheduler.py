"""Timezone-aware scheduling and duplicate-delivery guards for RiseMail."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from risemail.state_store import DeliveryState


def current_local_datetime(timezone: ZoneInfo, now: datetime | None = None) -> datetime:
    """Return the current datetime converted to the configured timezone."""
    if now is None:
        return datetime.now(tz=timezone)
    if now.tzinfo is None:
        return now.replace(tzinfo=timezone)
    return now.astimezone(timezone)


def today_iso(timezone: ZoneInfo, now: datetime | None = None) -> str:
    """Return today's date in YYYY-MM-DD format for the configured timezone."""
    return current_local_datetime(timezone, now).date().isoformat()


def format_date_label(timezone: ZoneInfo, now: datetime | None = None) -> str:
    """Format a readable date label for email headers, e.g. 'Sunday, Jan 03, 2027'."""
    return current_local_datetime(timezone, now).strftime("%A, %b %d, %Y")


def is_weekly_day(timezone: ZoneInfo, now: datetime | None = None) -> bool:
    """Return True if today is Sunday (weekday 6) in the configured timezone."""
    return current_local_datetime(timezone, now).weekday() == 6


def should_send_daily(state: DeliveryState, date_str: str, force: bool = False) -> bool:
    """Check whether today's Daily Rise email is allowed to send."""
    if force:
        return True
    return state.last_daily_date != date_str


def should_send_weekly(state: DeliveryState, date_str: str, force: bool = False) -> bool:
    """Check whether this week's Weekly Growth email is allowed to send."""
    if force:
        return True
    return state.last_weekly_date != date_str
