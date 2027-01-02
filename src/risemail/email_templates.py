"""HTML and plain-text email rendering with permanent RiseMail brand identity."""

from __future__ import annotations

import html
from dataclasses import dataclass
from pathlib import Path
from string import Template

from risemail.brand_theme import LOGO_ICON_URL, BrandTheme, get_theme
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


def _default_linkedin_post(quote: DailyQuote) -> str:
    author = quote.author or "Anonymous"
    return (
        f"\"{quote.quote}\"\n"
        f"— {author}\n\n"
        f"{quote.explanation}\n\n"
        f"Today's tiny challenge: {quote.action}\n\n"
        "#PersonalGrowth #DailyRise #Consistency"
    )


def _brand_vars(theme: BrandTheme, mascot_url: str | None = None, logo_icon_url: str = LOGO_ICON_URL) -> dict[str, str]:
    return {
        "bg_color": theme.background_hex,
        "card_gradient": theme.card_gradient_css,
        "accent_color": theme.accent_hex,
        "secondary_color": theme.secondary_hex,
        "badge_bg": theme.badge_bg_hex,
        "badge_border": theme.badge_border_hex,
        "theme_name": html.escape(theme.display_name),
        "mascot_url": html.escape(mascot_url or theme.hero_gif_url, quote=True),
        "logo_icon_url": html.escape(logo_icon_url, quote=True),
    }


def render_daily_email(
    quote: DailyQuote,
    date_label: str,
    template_path: Path,
    theme: BrandTheme | None = None,
    mascot_url: str | None = None,
) -> RenderedEmail:
    """Render the Daily Rise email with the consistent RiseMail/Risi identity."""
    active_theme = theme or get_theme()
    template = _load_template(template_path)
    author = quote.author or "Anonymous"
    linkedin_post = quote.linkedin_post or _default_linkedin_post(quote)

    html_body = template.safe_substitute(
        **_brand_vars(active_theme, mascot_url=mascot_url),
        date_label=html.escape(date_label),
        quote=html.escape(quote.quote),
        author=html.escape(author),
        explanation=html.escape(quote.explanation),
        action=html.escape(quote.action),
        linkedin_post=html.escape(linkedin_post).replace("\n", "<br>"),
    )

    text_body = (
        f"RiseMail — Daily Rise ({date_label})\n\n"
        f"\"{quote.quote}\"\n"
        f"— {author}\n\n"
        f"A thought to carry:\n{quote.explanation}\n\n"
        f"Today's Little Mission:\n{quote.action}\n\n"
        f"Ready for LinkedIn:\n{linkedin_post}\n"
    )

    subject = f"Daily Rise ({date_label}): Your Morning Spark"
    return RenderedEmail(subject=subject, html_body=html_body, text_body=text_body)


def render_weekly_email(
    lesson: WeeklyLesson,
    date_label: str,
    template_path: Path,
    theme: BrandTheme | None = None,
    mascot_url: str | None = None,
) -> RenderedEmail:
    """Render the Weekly Growth email with the consistent RiseMail/Risi identity."""
    active_theme = theme or get_theme()
    template = _load_template(template_path)
    source = lesson.source or "Personal Growth Library"
    challenge_items_html = "\n                  ".join(
        f"<li style=\"margin-bottom:8px;\">{html.escape(step)}</li>"
        for step in lesson.seven_day_challenge
    )

    html_body = template.safe_substitute(
        **_brand_vars(active_theme, mascot_url=mascot_url),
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
