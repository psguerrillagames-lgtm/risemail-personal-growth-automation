"""Unit tests for delivery state persistence."""

from pathlib import Path

from risemail.state_store import DeliveryState, load_state, save_state


def test_load_state_missing_file_returns_defaults(tmp_path: Path) -> None:
    state = load_state(tmp_path / "missing_state.json")

    assert state.sent_quote_ids == []
    assert state.sent_lesson_ids == []
    assert state.last_daily_date is None
    assert state.last_weekly_date is None


def test_save_and_load_state_round_trip(tmp_path: Path) -> None:
    state_file = tmp_path / "data" / "state.json"
    original = DeliveryState(
        sent_quote_ids=["q001", "q002"],
        sent_lesson_ids=["w001"],
        last_daily_date="2027-01-01",
        last_weekly_date="2026-12-27",
    )

    save_state(state_file, original)
    loaded = load_state(state_file)

    assert loaded == original


def test_load_state_corrupt_json_returns_defaults(tmp_path: Path) -> None:
    state_file = tmp_path / "state.json"
    state_file.write_text("{not valid json", encoding="utf-8")

    state = load_state(state_file)

    assert state == DeliveryState()
