"""Shared JSON loading and validation helpers for RiseMail content."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ContentError(ValueError):
    """Raised when a content JSON file is missing, unreadable, or invalid."""


def load_json_records(
    file_path: Path,
    required_fields: tuple[str, ...],
    item_label: str = "record",
) -> list[dict[str, Any]]:
    """Load a JSON list of objects and validate that required fields are present."""
    if not file_path.exists():
        raise ContentError(f"Content file not found: {file_path}")

    try:
        raw_data = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ContentError(f"Invalid JSON in {file_path}: {exc}") from exc

    if not isinstance(raw_data, list) or not raw_data:
        raise ContentError(f"Expected a non-empty JSON list in {file_path}")

    seen_ids: set[str] = set()
    for index, record in enumerate(raw_data, start=1):
        if not isinstance(record, dict):
            raise ContentError(
                f"Invalid {item_label} at position {index} in {file_path}: expected a JSON object."
            )

        missing = [field for field in required_fields if field not in record]
        if missing:
            raise ContentError(
                f"{item_label.capitalize()} #{index} in {file_path} is missing fields: {', '.join(missing)}"
            )

        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id.strip():
            raise ContentError(
                f"{item_label.capitalize()} #{index} in {file_path} must have a non-empty string 'id'."
            )
        if record_id in seen_ids:
            raise ContentError(
                f"Duplicate {item_label} id '{record_id}' found in {file_path}."
            )
        seen_ids.add(record_id)

    return raw_data
