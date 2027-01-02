"""Permanent RiseMail brand identity, Risi expressions, and atmospheric themes."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

BRAND_BASE_URL = (
    "https://raw.githubusercontent.com/psguerrillagames-lgtm/"
    "risemail-personal-growth-automation/main/assets"
)

MASCOT_NAME = "Risi"
BRAND_TAGLINE = "Your daily dose of growth"
BRAND_FOOTER = "Small steps. Consistent growth."

# Permanent reusable PNG brand assets
LOGO_ICON_URL = f"{BRAND_BASE_URL}/brand/risemail_icon.png"
STATIC_RISI_URL = f"{BRAND_BASE_URL}/brand/risi_static.png"
SLEEPING_RISI_URL = f"{BRAND_BASE_URL}/brand/risi_sleeping.png"
BULB_ICON_URL = f"{BRAND_BASE_URL}/brand/icon_bulb.png"
ROCKET_ICON_URL = f"{BRAND_BASE_URL}/brand/icon_rocket.png"

# Four consistent Risi mascot expressions
RISI_EXPRESSIONS: dict[str, str] = {
    "greeting": f"{BRAND_BASE_URL}/brand/risi_static.png",
    "sleeping": f"{BRAND_BASE_URL}/brand/risi_sleeping.png",
    "celebrating": f"{BRAND_BASE_URL}/brand/risi_celebrating.png",
    "reading": f"{BRAND_BASE_URL}/brand/risi_reading.png",
}

# Friendly V2 atmosphere aliases mapped to canonical theme keys
THEME_ALIASES: dict[str, str] = {
    "night": "floating_stars",
    "winter": "snowfall",
    "rain": "rain_droplets",
    "sunrise": "sunshine_sparkles",
    "spring": "spring_petals",
}


@dataclass(frozen=True)
class BrandTheme:
    """Visual ambient theme layered around the permanent RiseMail/Risi identity."""

    key: str
    display_name: str
    background_hex: str
    card_gradient_css: str
    accent_hex: str
    secondary_hex: str
    badge_bg_hex: str
    badge_border_hex: str
    ambient_glyph: str
    hero_gif_url: str
    hero_static_url: str


AMBIENT_THEMES: dict[str, BrandTheme] = {
    "floating_stars": BrandTheme(
        key="floating_stars",
        display_name="Night",
        background_hex="#09071a",
        card_gradient_css="linear-gradient(180deg,#0f0c29 0%,#1d1547 38%,#140f33 78%,#120d2e 100%)",
        accent_hex="#fde047",
        secondary_hex="#c4b5fd",
        badge_bg_hex="#1e1844",
        badge_border_hex="#fde047",
        ambient_glyph="✦",
        hero_gif_url=f"{BRAND_BASE_URL}/ambient/risi_floating_stars.gif",
        hero_static_url=STATIC_RISI_URL,
    ),
    "snowfall": BrandTheme(
        key="snowfall",
        display_name="Winter",
        background_hex="#0b1528",
        card_gradient_css="linear-gradient(180deg,#0f1d3a 0%,#1e3a5f 45%,#10203a 100%)",
        accent_hex="#e0f2fe",
        secondary_hex="#93c5fd",
        badge_bg_hex="#172d4d",
        badge_border_hex="#7dd3fc",
        ambient_glyph="❄",
        hero_gif_url=f"{BRAND_BASE_URL}/ambient/risi_snowfall.gif",
        hero_static_url=STATIC_RISI_URL,
    ),
    "rain_droplets": BrandTheme(
        key="rain_droplets",
        display_name="Rain",
        background_hex="#0a1622",
        card_gradient_css="linear-gradient(180deg,#0f2030 0%,#19364f 45%,#0f1e2c 100%)",
        accent_hex="#67e8f9",
        secondary_hex="#a5b4fc",
        badge_bg_hex="#142d40",
        badge_border_hex="#38bdf8",
        ambient_glyph="•",
        hero_gif_url=f"{BRAND_BASE_URL}/ambient/risi_rain_droplets.gif",
        hero_static_url=STATIC_RISI_URL,
    ),
    "sunshine_sparkles": BrandTheme(
        key="sunshine_sparkles",
        display_name="Sunrise",
        background_hex="#1c1428",
        card_gradient_css="linear-gradient(180deg,#2a1d3d 0%,#4c2d5e 45%,#231833 100%)",
        accent_hex="#fde047",
        secondary_hex="#fdba74",
        badge_bg_hex="#3b2640",
        badge_border_hex="#fbbf24",
        ambient_glyph="✦",
        hero_gif_url=f"{BRAND_BASE_URL}/ambient/risi_sunshine_sparkles.gif",
        hero_static_url=STATIC_RISI_URL,
    ),
    "spring_petals": BrandTheme(
        key="spring_petals",
        display_name="Spring",
        background_hex="#1c1028",
        card_gradient_css="linear-gradient(180deg,#29153b 0%,#4a2257 45%,#1f1130 100%)",
        accent_hex="#f9a8d4",
        secondary_hex="#fde68a",
        badge_bg_hex="#3b1d45",
        badge_border_hex="#f472b6",
        ambient_glyph="✿",
        hero_gif_url=f"{BRAND_BASE_URL}/ambient/risi_spring_petals.gif",
        hero_static_url=STATIC_RISI_URL,
    ),
}

DEFAULT_THEME_KEY = "floating_stars"


def get_theme(theme_key: str | None = None, on_date: date | None = None) -> BrandTheme:
    """Resolve an ambient theme deterministically by key, alias, or date.

    Risi's design, logo, and brand identity never change across themes.
    """
    if theme_key:
        normalized = theme_key.strip().lower()
        canonical = THEME_ALIASES.get(normalized, normalized)
        if canonical not in AMBIENT_THEMES:
            valid = ", ".join(sorted([*AMBIENT_THEMES.keys(), *THEME_ALIASES.keys()]))
            raise ValueError(f"Unknown RiseMail theme '{theme_key}'. Choose one of: {valid}")
        return AMBIENT_THEMES[canonical]

    if on_date is not None:
        return select_deterministic_theme(on_date)

    return AMBIENT_THEMES[DEFAULT_THEME_KEY]


def select_deterministic_theme(on_date: date) -> BrandTheme:
    """Select one atmospheric theme deterministically from the calendar date."""
    month = on_date.month
    if month in (12, 1):
        return AMBIENT_THEMES["floating_stars"]
    if month == 2:
        return AMBIENT_THEMES["snowfall"]
    if month in (3, 4):
        return AMBIENT_THEMES["spring_petals"]
    if month in (5, 6):
        return AMBIENT_THEMES["sunshine_sparkles"]
    if month in (7, 8, 9):
        return AMBIENT_THEMES["rain_droplets"]
    # Oct–Nov alternate cleanly between night and sunrise by ISO day parity
    return AMBIENT_THEMES["floating_stars" if on_date.day % 2 == 0 else "sunshine_sparkles"]
