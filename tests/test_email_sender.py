"""Unit tests for Gmail API message building and sending."""

import base64
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from risemail.email_sender import (
    EmailDeliveryError,
    build_raw_message,
    load_gmail_credentials,
    send_email,
)
from risemail.email_templates import RenderedEmail


def _sample_email() -> RenderedEmail:
    return RenderedEmail(
        subject="Daily Rise: Test",
        html_body="<h1>Hello</h1>",
        text_body="Hello",
    )


def test_build_raw_message_encodes_headers_and_body() -> None:
    payload = build_raw_message("user@example.com", "RiseMail", _sample_email())

    assert "raw" in payload
    decoded = base64.urlsafe_b64decode(payload["raw"]).decode("utf-8")
    assert "To: user@example.com" in decoded
    assert "Subject: Daily Rise: Test" in decoded
    assert "Hello" in decoded
    assert "<h1>Hello</h1>" in decoded


def test_load_gmail_credentials_missing_token_non_interactive_raises(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("GMAIL_TOKEN_JSON", raising=False)

    with pytest.raises(EmailDeliveryError):
        load_gmail_credentials(
            credentials_path=tmp_path / "credentials.json",
            token_path=tmp_path / "token.json",
            interactive=False,
        )


def test_send_email_returns_message_id() -> None:
    mock_service = MagicMock()
    (
        mock_service.users.return_value
        .messages.return_value
        .send.return_value
        .execute.return_value
    ) = {"id": "msg-12345"}

    message_id = send_email(mock_service, "user@example.com", "RiseMail", _sample_email())

    assert message_id == "msg-12345"
    mock_service.users.return_value.messages.return_value.send.assert_called_once()
