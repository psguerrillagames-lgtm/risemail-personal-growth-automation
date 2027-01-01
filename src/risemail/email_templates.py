"""HTML and plain-text email rendering for RiseMail."""

from __future__ import annotations

import html
from dataclasses import dataclass
from pathlib import Path
from string import Template

from risemail.lesson_manager import WeeklyLesson
from risemail.quote_manager import DailyQuote


@dataclass(frozen=True)
class RenderedEmail:
    """Rendered email subject with HTML and plain-text bodies."""

    subject: str
    html_body: str
    text_body: str


def _load_template(template_path: Path) -> Template:
    if not template_path.exists():
        raise FileNotFoundError(f"Email template not found: {template_path}")
    return Template(template_path.read_text(encoding="utf-8"))


def render_daily_email(
    quote: DailyQuote,
    date_label: str,
    template_path: Path,
) -> RenderedEmail:
    """Render the Daily Rise email from a quote and HTML template."""
    template = _load_template(template_path)
    author = quote.author or "Anonymous"

    html_body = template.safe_substitute(
        date_label=html.escape(date_label),
        quote=html.escape(quote.quote),
        author=html.escape(author),
        explanation=html.escape(quote.explanation),
        action=html.escape(quote.action),
    )

    text_body = (
        f"RiseMail — Daily Rise ({date_label})\n\n"
        f"\"{quote.quote}\"\n"
        f"— {author}\n\n"
        f"Why It Matters:\n{quote.explanation}\n\n"
        f"Today's Action:\n{quote.action}\n"
    )

    subject = f"Daily Rise ({date_label}): Your Morning Spark"
    return RenderedEmail(subject=subject, html_body=html_body, text_body=text_body)


def render_weekly_email(
    lesson: WeeklyLesson,
    date_label: str,
    template_path: Path,
) -> RenderedEmail:
    """Render the Weekly Growth email from a lesson and HTML template."""
    template = _load_template(template_path)
    source = lesson.source or "Personal Growth Library"
    challenge_items_html = "\n                ".join(
        f"<li style=\"margin-bottom:6px;\">{html.escape(step)}</li>"
        for step in lesson.seven_day_challenge
    )

    html_body = template.safe_substitute(
        date_label=html.escape(date_label),
        title=html.escape(lesson.title),
        category=html.escape(lesson.category),
        source=html.escape(source),
        summary=html.escape(lesson.summary),
        explanation=html.escape(lesson.explanation),
        real_world_application=html.escape(lesson.real_world_application),
        challenge_items=challenge_items_html,
    )

    challenge_text = "\n".join(
        f"{index}. {step}" for index, step in enumerate(lesson.seven_day_challenge, start=1)
    )
    text_body = (
        f"RiseMail — Weekly Growth ({date_label})\n"
        f"{lesson.title} [{lesson.category}]\n"
        f"Source: {source}\n\n"
        f"{lesson.summary}\n\n"
        f"Core Lesson:\n{lesson.explanation}\n\n"
        f"Real-World Application:\n{lesson.real_world_application}\n\n"
        f"Seven-Day Challenge:\n{challenge_text}\n"
    )

    subject = f"Weekly Growth ({date_label}): {lesson.title}"
    return RenderedEmail(subject=subject, html_body=html_body, text_body=text_body)
