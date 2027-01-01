"""Unit tests for RiseMail configuration loading and validation."""

import pytest

from risemail.config import load_config, validate_timezone


def test_validate_timezone_accepts_asia_kolkata() -> None:
    assert validate_timezone("Asia/Kolkata") == "Asia/Kolkata"


def test_validate_timezone_rejects_invalid_name() -> None:
    with pytest.raises(ValueError):
        validate_timezone("Mars/Olympus_Mons")


def test_load_config_requires_recipient_when_requested(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("RISEMAIL_RECIPIENT", raising=False)

    with pytest.raises(ValueError):
        load_config(require_recipient=True)


def test_load_config_defaults_to_asia_kolkata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("RISEMAIL_TIMEZONE", raising=False)
    monkeypatch.setenv("RISEMAIL_RECIPIENT", "user@example.com")

    config = load_config(require_recipient=True)

    assert config.timezone_name == "Asia/Kolkata"
    assert config.recipient_email == "user@example.com"
