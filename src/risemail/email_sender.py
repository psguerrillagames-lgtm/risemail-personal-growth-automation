"""Gmail API OAuth 2.0 authentication and email delivery for RiseMail."""

from __future__ import annotations

import base64
import json
import os
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from risemail.email_templates import RenderedEmail

# Least-privilege scope: only allows sending emails, never reading inbox.
GMAIL_SEND_SCOPE = ["https://www.googleapis.com/auth/gmail.send"]


class EmailDeliveryError(RuntimeError):
    """Raised when Gmail authentication or message delivery fails."""


def build_raw_message(
    recipient_email: str,
    sender_name: str,
    rendered: RenderedEmail,
) -> dict[str, str]:
    """Create a base64url-encoded Gmail API raw message payload."""
    message = EmailMessage()
    message["To"] = recipient_email
    message["From"] = f"{sender_name} <me>"
    message["Subject"] = rendered.subject

    # Plain-text fallback first, HTML alternative second.
    message.set_content(rendered.text_body)
    message.add_alternative(rendered.html_body, subtype="html")

    encoded = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    return {"raw": encoded}


def load_gmail_credentials(
    credentials_path: Path,
    token_path: Path,
    interactive: bool = False,
) -> Credentials:
    """Load, refresh, or (optionally) interactively create Gmail OAuth 2.0 credentials.

    In CI/CD (GitHub Actions), supply the serialized token via the
    GMAIL_TOKEN_JSON environment variable so no secret files are committed.
    """
    creds: Credentials | None = None

    token_env = os.getenv("GMAIL_TOKEN_JSON", "").strip()
    if token_env:
        try:
            token_info = json.loads(token_env)
            creds = Credentials.from_authorized_user_info(token_info, GMAIL_SEND_SCOPE)
        except Exception as exc:  # pragma: no cover - defensive guard for malformed secrets
            raise EmailDeliveryError(f"Invalid GMAIL_TOKEN_JSON secret: {exc}") from exc
    elif token_path.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path), GMAIL_SEND_SCOPE)
        except Exception as exc:
            raise EmailDeliveryError(f"Could not read token file '{token_path}': {exc}") from exc

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as exc:
            raise EmailDeliveryError(
                f"Failed to refresh Gmail OAuth token. Re-authenticate locally: {exc}"
            ) from exc

        if not token_env:
            token_path.write_text(creds.to_json(), encoding="utf-8")
        return creds

    if not interactive:
        raise EmailDeliveryError(
            "Valid Gmail OAuth token not found. Run locally with --auth once to generate token.json, "
            "or set GMAIL_TOKEN_JSON in GitHub Secrets."
        )

    if not credentials_path.exists():
        raise EmailDeliveryError(
            f"OAuth client file not found at '{credentials_path}'. "
            "Download credentials.json from Google Cloud Console and keep it out of Git."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), GMAIL_SEND_SCOPE)
    creds = flow.run_local_server(port=0)
    token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds


def build_gmail_service(credentials: Credentials) -> Any:
    """Build the authenticated Gmail API service client."""
    return build("gmail", "v1", credentials=credentials, cache_discovery=False)


def send_email(
    service: Any,
    recipient_email: str,
    sender_name: str,
    rendered: RenderedEmail,
) -> str:
    """Send an email via the Gmail API and return the sent message ID."""
    payload = build_raw_message(recipient_email, sender_name, rendered)
    try:
        response = (
            service.users()
            .messages()
            .send(userId="me", body=payload)
            .execute()
        )
    except HttpError as exc:
        raise EmailDeliveryError(f"Gmail API error while sending email: {exc}") from exc

    message_id = response.get("id")
    if not isinstance(message_id, str) or not message_id:
        raise EmailDeliveryError("Gmail API did not return a message ID.")
    return message_id
