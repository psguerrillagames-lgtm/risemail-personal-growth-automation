"""Weekly lesson loading and rotation for RiseMail."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from risemail.content_loader import ContentError, load_json_records

REQUIRED_LESSON_FIELDS = (
    "id",
    "title",
    "category",
    "summary",
    "explanation",
    "real_world_application",
    "seven_day_challenge",
)


@dataclass(frozen=True)
class WeeklyLesson:
    """Represents one Weekly Growth personal development lesson."""

    id: str
    title: str
    category: str
    source: str | None
    summary: str
    explanation: str
    real_world_application: str
    seven_day_challenge: tuple[str, ...]


def load_lessons(lessons_path: Path) -> list[WeeklyLesson]:
    """Load and validate weekly lessons from a JSON file."""
    records = load_json_records(
        lessons_path,
        required_fields=REQUIRED_LESSON_FIELDS,
        item_label="lesson",
    )

    lessons: list[WeeklyLesson] = []
    for record in records:
        challenge_raw = record["seven_day_challenge"]
        if (
            not isinstance(challenge_raw, list)
            or len(challenge_raw) != 7
            or not all(isinstance(step, str) and step.strip() for step in challenge_raw)
        ):
            raise ContentError(
                f"Lesson '{record['id']}' must include exactly 7 non-empty 'seven_day_challenge' steps."
            )

        source_raw = record.get("source")
        source = source_raw.strip() if isinstance(source_raw, str) and source_raw.strip() else None

        lessons.append(
            WeeklyLesson(
                id=record["id"].strip(),
                title=str(record["title"]).strip(),
                category=str(record["category"]).strip(),
                source=source,
                summary=str(record["summary"]).strip(),
                explanation=str(record["explanation"]).strip(),
                real_world_application=str(record["real_world_application"]).strip(),
                seven_day_challenge=tuple(step.strip() for step in challenge_raw),
            )
        )
    return lessons


def select_next_lesson(
    lessons: list[WeeklyLesson],
    sent_lesson_ids: list[str],
) -> tuple[WeeklyLesson, list[str]]:
    """Select the next weekly lesson without repetition, resetting once all are used."""
    if not lessons:
        raise ContentError("Cannot select a lesson from an empty list.")

    sent_set = set(sent_lesson_ids)
    remaining = [lesson for lesson in lessons if lesson.id not in sent_set]

    if not remaining:
        selected = lessons[0]
        return selected, [selected.id]

    selected = remaining[0]
    return selected, [*sent_lesson_ids, selected.id]
