"""HTML and plain-text email rendering with permanent RiseMail V2 identity."""

from __future__ import annotations

import html
from dataclasses import dataclass
from pathlib import Path
from string import Template
from urllib.parse import urlencode

from risemail.brand_theme import (
    BULB_ICON_URL,
    LOGO_ICON_URL,
    RISI_EXPRESSIONS,
    ROCKET_ICON_URL,
    SLEEPING_RISI_URL,
    BrandTheme,
    get_theme,
)
from risemail.lesson_manager import WeeklyLesson
from risemail.quote_manager import DailyQuote

FEEDBACK_CHOICES = ("Inspired", "Calm", "Focused", "Neutral")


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


def build_feedback_links(base_url: str, entry_id: str) -> list[tuple[str, str]]:
    """Build safe external HTTPS feedback links (no unsupported email JS)."""
    clean_base = base_url.strip().rstrip("/")
    if not clean_base.startswith("https://"):
        raise ValueError("Feedback base URL must use https://")

    links: list[tuple[str, str]] = []
    for mood in FEEDBACK_CHOICES:
        query = urlencode({"entry": entry_id, "mood": mood.lower()})
        links.append((mood, f"{clean_base}?{query}"))
    return links


def _render_streak_block(verified_streak_days: int | None) -> str:
    """Only display a streak pill when backed by verified external confirmation."""
    if not verified_streak_days or verified_streak_days < 1:
        return ""
    label = "day" if verified_streak_days == 1 else "days"
    return (
        '<p style="margin:6px 0 0;font-size:11px;font-weight:700;color:#fde047;">'
        f"Verified streak: {verified_streak_days} {label}"
        "</p>"
    )


def _render_feedback_block(feedback_base_url: str | None, entry_id: str) -> str:
    if not feedback_base_url or not feedback_base_url.strip().startswith("https://"):
        return ""
    buttons = " &nbsp; ".join(
        f'<a href="{html.escape(url, quote=True)}" '
        'style="display:inline-block;padding:5px 11px;border-radius:999px;'
        'border:1px solid #4c3d8f;background-color:#18133a;color:#e2e8f0;'
        f'text-decoration:none;font-size:11px;font-weight:600;">{html.escape(mood)}</a>'
        for mood, url in build_feedback_links(feedback_base_url, entry_id)
    )
    return (
        '<tr><td align="center" style="padding:2px 20px 14px;">'
        '<p style="margin:0 0 8px;font-size:11px;color:#cbd5e1;">How did today&rsquo;s note feel?</p>'
        f"{buttons}</td></tr>"
    )


def _brand_vars(
    theme: BrandTheme,
    mascot_url: str | None = None,
    logo_icon_url: str = LOGO_ICON_URL,
) -> dict[str, str]:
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
        "bulb_icon_url": html.escape(BULB_ICON_URL, quote=True),
        "rocket_icon_url": html.escape(ROCKET_ICON_URL, quote=True),
        "sleeping_risi_url": html.escape(SLEEPING_RISI_URL, quote=True),
        "reading_risi_url": html.escape(RISI_EXPRESSIONS["reading"], quote=True),
    }


def render_daily_email(
    quote: DailyQuote,
    date_label: str,
    template_path: Path,
    theme: BrandTheme | None = None,
    mascot_url: str | None = None,
    verified_streak_days: int | None = None,
    feedback_base_url: str | None = None,
) -> RenderedEmail:
    """Render the Daily Rise V2 email with consistent RiseMail/Risi identity."""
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
        streak_block=_render_streak_block(verified_streak_days),
        feedback_block=_render_feedback_block(feedback_base_url, quote.id),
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
    feedback_base_url: str | None = None,
) -> RenderedEmail:
    """Render the concise Weekly Special Edition email with Risi reading a journal."""
    active_theme = theme or get_theme()
    template = _load_template(template_path)
    source = lesson.source or "Personal Growth Library"
    challenge_items_html = "\n                    ".join(
        f'<li style="margin-bottom:6px;">{html.escape(step)}</li>'
        for step in lesson.seven_day_challenge
    )

    html_body = template.safe_substitute(
        **_brand_vars(active_theme, mascot_url=mascot_url or RISI_EXPRESSIONS["reading"]),
        date_label=html.escape(date_label),
        title=html.escape(lesson.title),
        category=html.escape(lesson.category),
        source=html.escape(source),
        summary=html.escape(lesson.summary),
        explanation=html.escape(lesson.explanation),
        real_world_application=html.escape(lesson.real_world_application),
        challenge_items=challenge_items_html,
        feedback_block=_render_feedback_block(feedback_base_url, lesson.id),
    )

    challenge_text = "\n".join(
        f"{index}. {step}" for index, step in enumerate(lesson.seven_day_challenge, start=1)
    )
    text_body = (
        f"RiseMail — Weekly Special Edition ({date_label})\n"
        f"{lesson.title} [{lesson.category}]\n"
        f"Source: {source}\n\n"
        f"{lesson.summary}\n\n"
        f"Life Principle:\n{lesson.explanation}\n\n"
        f"Practical Technique:\n{lesson.real_world_application}\n\n"
        f"Seven-Day Reflection & Challenge:\n{challenge_text}\n"
    )

    subject = f"Weekly Growth ({date_label}): {lesson.title}"
    return RenderedEmail(subject=subject, html_body=html_body, text_body=text_body)
