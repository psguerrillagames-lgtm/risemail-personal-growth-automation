"""Unit tests for timezone-aware scheduling and duplicate guards."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from risemail.scheduler import (
    is_weekly_day,
    should_send_daily,
    should_send_weekly,
    today_iso,
)
from risemail.state_store import DeliveryState

IST = ZoneInfo("Asia/Kolkata")


def test_today_iso_converts_utc_to_ist() -> None:
    # 2027-01-02 20:00 UTC is 2027-01-03 01:30 IST (Sunday)
    utc_time = datetime(2027, 1, 2, 20, 0, tzinfo=timezone.utc)

    assert today_iso(IST, now=utc_time) == "2027-01-03"
    assert is_weekly_day(IST, now=utc_time) is True


def test_should_send_daily_blocks_duplicate_same_day() -> None:
    state = DeliveryState(last_daily_date="2027-01-03")

    assert should_send_daily(state, "2027-01-03") is False
    assert should_send_daily(state, "2027-01-03", force=True) is True
    assert should_send_daily(state, "2027-01-04") is True


def test_should_send_weekly_blocks_duplicate_same_day() -> None:
    state = DeliveryState(last_weekly_date="2027-01-03")

    assert should_send_weekly(state, "2027-01-03") is False
    assert should_send_weekly(state, "2027-01-10") is True
