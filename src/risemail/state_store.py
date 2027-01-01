"""Persistent delivery state for preventing duplicates and repetition."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DeliveryState:
    """Tracks which content was sent and on which dates."""

    sent_quote_ids: list[str] = field(default_factory=list)
    sent_lesson_ids: list[str] = field(default_factory=list)
    last_daily_date: str | None = None
    last_weekly_date: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Serialize state to a JSON-compatible dictionary."""
        return {
            "sent_quote_ids": self.sent_quote_ids,
            "sent_lesson_ids": self.sent_lesson_ids,
            "last_daily_date": self.last_daily_date,
            "last_weekly_date": self.last_weekly_date,
        }


def load_state(state_path: Path) -> DeliveryState:
    """Load delivery state from disk, returning empty defaults if missing."""
    if not state_path.exists():
        return DeliveryState()

    try:
        raw = json.loads(state_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return DeliveryState()

    if not isinstance(raw, dict):
        return DeliveryState()

    sent_quotes = raw.get("sent_quote_ids", [])
    sent_lessons = raw.get("sent_lesson_ids", [])

    return DeliveryState(
        sent_quote_ids=[str(item) for item in sent_quotes] if isinstance(sent_quotes, list) else [],
        sent_lesson_ids=[str(item) for item in sent_lessons] if isinstance(sent_lessons, list) else [],
        last_daily_date=raw.get("last_daily_date") if isinstance(raw.get("last_daily_date"), str) else None,
        last_weekly_date=raw.get("last_weekly_date") if isinstance(raw.get("last_weekly_date"), str) else None,
    )


def save_state(state_path: Path, state: DeliveryState) -> None:
    """Write delivery state atomically to disk."""
    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = state_path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(state.to_dict(), indent=2) + "\n", encoding="utf-8")
    tmp_path.replace(state_path)
