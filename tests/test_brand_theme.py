"""Unit tests for the permanent RiseMail brand identity and ambient themes."""

from datetime import date

import pytest

from risemail.brand_theme import (
    AMBIENT_THEMES,
    LOGO_ICON_URL,
    MASCOT_NAME,
    RISI_EXPRESSIONS,
    STATIC_RISI_URL,
    get_theme,
    select_deterministic_theme,
)


def test_all_five_ambient_themes_exist() -> None:
    expected = {
        "floating_stars",
        "snowfall",
        "rain_droplets",
        "sunshine_sparkles",
        "spring_petals",
    }
    assert set(AMBIENT_THEMES.keys()) == expected
    assert MASCOT_NAME == "Risi"


def test_all_four_risi_expressions_defined() -> None:
    assert set(RISI_EXPRESSIONS.keys()) == {
        "greeting",
        "sleeping",
        "celebrating",
        "reading",
    }
    assert all(url.endswith(".png") for url in RISI_EXPRESSIONS.values())


def test_v2_theme_aliases_resolve_cleanly() -> None:
    assert get_theme("night").key == "floating_stars"
    assert get_theme("winter").key == "snowfall"
    assert get_theme("rain").key == "rain_droplets"
    assert get_theme("sunrise").key == "sunshine_sparkles"
    assert get_theme("spring").key == "spring_petals"


def test_every_theme_shares_permanent_logo_and_static_fallback() -> None:
    for theme in AMBIENT_THEMES.values():
        assert theme.hero_static_url == STATIC_RISI_URL
        assert theme.hero_gif_url.endswith(".gif")
        assert LOGO_ICON_URL.endswith("risemail_icon.png")


def test_get_theme_rejects_unknown_name() -> None:
    with pytest.raises(ValueError):
        get_theme("lava_volcano")


def test_get_theme_seasonal_selection() -> None:
    assert get_theme(on_date=date(2027, 1, 2)).key == "floating_stars"
    assert get_theme(on_date=date(2027, 2, 14)).key == "snowfall"
    assert get_theme(on_date=date(2027, 3, 20)).key == "spring_petals"
    assert get_theme(on_date=date(2027, 5, 10)).key == "sunshine_sparkles"
    assert get_theme(on_date=date(2027, 8, 5)).key == "rain_droplets"
    assert select_deterministic_theme(date(2027, 10, 2)).key == "floating_stars"
    assert select_deterministic_theme(date(2027, 10, 3)).key == "sunshine_sparkles"
