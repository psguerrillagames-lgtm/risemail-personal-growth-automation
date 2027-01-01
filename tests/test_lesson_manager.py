"""Unit tests for weekly lesson loading and selection."""

import json
from pathlib import Path

import pytest

from risemail.content_loader import ContentError
from risemail.lesson_manager import load_lessons, select_next_lesson


def _make_lesson(lesson_id: str, title: str, challenge_len: int = 7) -> dict[str, object]:
    return {
        "id": lesson_id,
        "title": title,
        "category": "Productivity",
        "source": "Example Source",
        "summary": "Short summary.",
        "explanation": "Clear explanation.",
        "real_world_application": "Apply it daily.",
        "seven_day_challenge": [f"Day {i}" for i in range(1, challenge_len + 1)],
    }


def _write_lessons(path: Path, data: object) -> Path:
    file_path = path / "weekly_lessons.json"
    file_path.write_text(json.dumps(data), encoding="utf-8")
    return file_path


def test_load_lessons_valid(tmp_path: Path) -> None:
    lessons_file = _write_lessons(tmp_path, [_make_lesson("w1", "Deep Work")])

    lessons = load_lessons(lessons_file)

    assert len(lessons) == 1
    assert lessons[0].title == "Deep Work"
    assert len(lessons[0].seven_day_challenge) == 7


def test_load_lessons_requires_seven_challenge_steps(tmp_path: Path) -> None:
    lessons_file = _write_lessons(tmp_path, [_make_lesson("w1", "Short", challenge_len=3)])

    with pytest.raises(ContentError):
        load_lessons(lessons_file)


def test_select_next_lesson_avoids_repetition_and_resets(tmp_path: Path) -> None:
    lessons_file = _write_lessons(
        tmp_path,
        [_make_lesson("w1", "One"), _make_lesson("w2", "Two")],
    )
    lessons = load_lessons(lessons_file)

    first, history = select_next_lesson(lessons, [])
    second, history = select_next_lesson(lessons, history)
    third, history = select_next_lesson(lessons, history)

    assert first.id == "w1"
    assert second.id == "w2"
    assert third.id == "w1"
    assert history == ["w1"]
