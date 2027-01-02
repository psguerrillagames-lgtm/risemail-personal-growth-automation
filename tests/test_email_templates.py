"""Unit tests for HTML and plain-text email template rendering."""

from pathlib import Path

import pytest

from risemail.email_templates import (
    build_feedback_links,
    render_daily_email,
    render_weekly_email,
)
from risemail.lesson_manager import WeeklyLesson
from risemail.quote_manager import DailyQuote

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DAILY_TEMPLATE = PROJECT_ROOT / "templates" / "daily_email.html"
WEEKLY_TEMPLATE = PROJECT_ROOT / "templates" / "weekly_email.html"


def test_render_daily_email_escapes_html_and_handles_missing_author() -> None:
    quote = DailyQuote(
        id="q1",
        quote="Focus < Distractions",
        author=None,
        explanation="Protect your attention.",
        action="Mute notifications.",
    )

    rendered = render_daily_email(quote, "Friday, Jan 01, 2027", DAILY_TEMPLATE)

    assert "Daily Rise" in rendered.subject
    assert "Focus &lt; Distractions" in rendered.html_body
    assert "Anonymous" in rendered.html_body
    assert "Focus < Distractions" in rendered.text_body
    assert "Verified streak:" not in rendered.html_body


def test_render_daily_email_supports_verified_streak_and_feedback_links() -> None:
    quote = DailyQuote(
        id="q2",
        quote="Consistency builds trust with yourself one calm morning at a time.",
        author="RiseMail",
        explanation="Long explanations wrap cleanly inside fixed-layout email cards.",
        action="Write down one tiny win today.",
    )

    rendered = render_daily_email(
        quote,
        "Saturday, Jan 02, 2027",
        DAILY_TEMPLATE,
        verified_streak_days=5,
        feedback_base_url="https://example.com/feedback",
    )

    assert "Verified streak: 5 days" in rendered.html_body
    assert "Inspired" in rendered.html_body
    assert "Calm" in rendered.html_body
    assert "Focused" in rendered.html_body
    assert "Neutral" in rendered.html_body
    assert "https://example.com/feedback?entry=q2&amp;mood=inspired" in rendered.html_body


def test_build_feedback_links_requires_https() -> None:
    with pytest.raises(ValueError):
        build_feedback_links("http://insecure.example.com", "q1")


def test_render_weekly_email_includes_all_seven_challenge_steps() -> None:
    lesson = WeeklyLesson(
        id="w1",
        title="Deep Work",
        category="Productivity",
        source="Cal Newport",
        summary="Single-task focus wins.",
        explanation="Switching tasks reduces quality.",
        real_world_application="Block 60 minutes daily.",
        seven_day_challenge=tuple(f"Day {i}: Focus" for i in range(1, 8)),
    )

    rendered = render_weekly_email(lesson, "Sunday, Jan 03, 2027", WEEKLY_TEMPLATE)

    assert "Deep Work" in rendered.subject
    assert "Productivity" in rendered.html_body
    assert "risi_reading.png" in rendered.html_body
    assert rendered.html_body.count("<li ") == 7
    assert "7. Day 7: Focus" in rendered.text_body
