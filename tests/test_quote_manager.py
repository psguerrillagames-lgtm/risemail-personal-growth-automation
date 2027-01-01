"""Unit tests for daily quote loading and selection."""

import json
from pathlib import Path

import pytest

from risemail.content_loader import ContentError
from risemail.quote_manager import load_quotes, select_next_quote


def _write_quotes(path: Path, data: object) -> Path:
    file_path = path / "daily_quotes.json"
    file_path.write_text(json.dumps(data), encoding="utf-8")
    return file_path


def test_load_quotes_valid(tmp_path: Path) -> None:
    quotes_file = _write_quotes(
        tmp_path,
        [
            {
                "id": "q1",
                "quote": "Start small.",
                "author": "Unknown",
                "explanation": "Small steps build momentum.",
                "action": "Write one line today.",
            },
            {
                "id": "q2",
                "quote": "Stay steady.",
                "explanation": "Consistency wins.",
                "action": "Keep your streak.",
            },
        ],
    )

    quotes = load_quotes(quotes_file)

    assert len(quotes) == 2
    assert quotes[0].author == "Unknown"
    assert quotes[1].author is None


def test_load_quotes_missing_field_raises(tmp_path: Path) -> None:
    quotes_file = _write_quotes(
        tmp_path,
        [{"id": "q1", "quote": "Missing fields."}],
    )

    with pytest.raises(ContentError):
        load_quotes(quotes_file)


def test_select_next_quote_avoids_repetition(tmp_path: Path) -> None:
    quotes_file = _write_quotes(
        tmp_path,
        [
            {"id": "q1", "quote": "One", "explanation": "E1", "action": "A1"},
            {"id": "q2", "quote": "Two", "explanation": "E2", "action": "A2"},
        ],
    )
    quotes = load_quotes(quotes_file)

    first, history = select_next_quote(quotes, [])
    second, history = select_next_quote(quotes, history)

    assert first.id == "q1"
    assert second.id == "q2"
    assert history == ["q1", "q2"]


def test_select_next_quote_resets_after_cycle(tmp_path: Path) -> None:
    quotes_file = _write_quotes(
        tmp_path,
        [
            {"id": "q1", "quote": "One", "explanation": "E1", "action": "A1"},
            {"id": "q2", "quote": "Two", "explanation": "E2", "action": "A2"},
        ],
    )
    quotes = load_quotes(quotes_file)

    selected, history = select_next_quote(quotes, ["q1", "q2"])

    assert selected.id == "q1"
    assert history == ["q1"]
