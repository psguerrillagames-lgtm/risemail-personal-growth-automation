"""CLI entry point and orchestration for RiseMail."""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime

from risemail.config import Config, load_config
from risemail.content_loader import ContentError
from risemail.email_sender import (
    EmailDeliveryError,
    build_gmail_service,
    load_gmail_credentials,
    send_email,
)
from risemail.email_templates import RenderedEmail, render_daily_email, render_weekly_email
from risemail.lesson_manager import load_lessons, select_next_lesson
from risemail.ollama_generator import (
    DEFAULT_OLLAMA_MODEL,
    OllamaGenerationError,
    generate_daily_quote_with_ollama,
)
from risemail.quote_manager import load_quotes, select_next_quote
from risemail.scheduler import (
    format_date_label,
    is_weekly_day,
    should_send_daily,
    should_send_weekly,
    today_iso,
)
from risemail.state_store import DeliveryState, load_state, save_state

logger = logging.getLogger("risemail")


def configure_logging(level_name: str) -> None:
    """Configure consistent console logging for local runs and GitHub Actions."""
    level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _deliver_or_preview(
    config: Config,
    rendered: RenderedEmail,
    dry_run: bool,
) -> str:
    if dry_run:
        logger.info("DRY RUN — Subject: %s", rendered.subject)
        logger.info("DRY RUN — Preview:\n%s", rendered.text_body)
        return "dry-run"

    credentials = load_gmail_credentials(
        credentials_path=config.credentials_path,
        token_path=config.token_path,
        interactive=False,
    )
    service = build_gmail_service(credentials)
    return send_email(service, config.recipient_email, config.sender_name, rendered)


def run_daily(
    config: Config,
    state: DeliveryState,
    date_str: str,
    date_label: str,
    dry_run: bool = False,
    force: bool = False,
    use_ollama: bool = False,
    ollama_model: str = DEFAULT_OLLAMA_MODEL,
) -> bool:
    """Send (or preview) the Daily Rise email. Returns True if executed."""
    if not should_send_daily(state, date_str, force=force):
        logger.info("Daily Rise already sent for %s; skipping duplicate delivery.", date_str)
        return False

    updated_history = state.sent_quote_ids
    quote = None

    if use_ollama:
        try:
            quote = generate_daily_quote_with_ollama(
                model=ollama_model,
                quote_id=f"ollama-{date_str}",
            )
            logger.info("Generated fresh Daily Rise quote via Ollama model '%s'.", ollama_model)
        except OllamaGenerationError as exc:
            logger.warning("Ollama unavailable (%s); falling back to daily_quotes.json.", exc)

    if quote is None:
        quotes = load_quotes(config.daily_quotes_path)
        quote, updated_history = select_next_quote(quotes, state.sent_quote_ids)

    rendered = render_daily_email(quote, date_label, config.daily_template_path)

    message_id = _deliver_or_preview(config, rendered, dry_run=dry_run)
    logger.info("Daily Rise processed (quote=%s, message_id=%s).", quote.id, message_id)

    if not dry_run:
        state.sent_quote_ids = updated_history
        state.last_daily_date = date_str
        save_state(config.state_path, state)
    return True


def run_weekly(
    config: Config,
    state: DeliveryState,
    date_str: str,
    date_label: str,
    dry_run: bool = False,
    force: bool = False,
) -> bool:
    """Send (or preview) the Weekly Growth email. Returns True if executed."""
    if not should_send_weekly(state, date_str, force=force):
        logger.info("Weekly Growth already sent for %s; skipping duplicate delivery.", date_str)
        return False

    lessons = load_lessons(config.weekly_lessons_path)
    lesson, updated_history = select_next_lesson(lessons, state.sent_lesson_ids)
    rendered = render_weekly_email(lesson, date_label, config.weekly_template_path)

    message_id = _deliver_or_preview(config, rendered, dry_run=dry_run)
    logger.info("Weekly Growth processed (lesson=%s, message_id=%s).", lesson.id, message_id)

    if not dry_run:
        state.sent_lesson_ids = updated_history
        state.last_weekly_date = date_str
        save_state(config.state_path, state)
    return True


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for RiseMail."""
    parser = argparse.ArgumentParser(
        prog="risemail",
        description="RiseMail personal growth email automation.",
    )
    parser.add_argument(
        "--mode",
        choices=("daily", "weekly", "auto"),
        default="daily",
        help="Execution mode: daily, weekly, or auto (daily every day + weekly on Sunday).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Render and log the email without calling the Gmail API or updating state.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Bypass the duplicate-delivery guard for the current date.",
    )
    parser.add_argument(
        "--auth",
        action="store_true",
        help="Run one-time interactive Gmail OAuth 2.0 setup to create token.json.",
    )
    parser.add_argument(
        "--use-ollama",
        action="store_true",
        help="Generate a fresh Daily Rise quote + LinkedIn draft using local Ollama.",
    )
    parser.add_argument(
        "--ollama-model",
        default=DEFAULT_OLLAMA_MODEL,
        help=f"Ollama model name to use with --use-ollama (default: {DEFAULT_OLLAMA_MODEL}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None, now: datetime | None = None) -> int:
    """Main entry point returning a process exit code."""
    args = parse_args(argv)

    try:
        config = load_config(require_recipient=not (args.dry_run or args.auth))
        configure_logging(config.log_level)

        if args.auth:
            load_gmail_credentials(
                credentials_path=config.credentials_path,
                token_path=config.token_path,
                interactive=True,
            )
            logger.info("Gmail OAuth token saved to %s (ignored by Git).", config.token_path)
            return 0

        date_str = today_iso(config.timezone, now=now)
        date_label = format_date_label(config.timezone, now=now)
        state = load_state(config.state_path)

        if args.mode in ("daily", "auto"):
            run_daily(
                config,
                state,
                date_str,
                date_label,
                dry_run=args.dry_run,
                force=args.force,
                use_ollama=args.use_ollama,
                ollama_model=args.ollama_model,
            )

        if args.mode == "weekly" or (args.mode == "auto" and is_weekly_day(config.timezone, now=now)):
            run_weekly(config, state, date_str, date_label, dry_run=args.dry_run, force=args.force)

        return 0
    except (ValueError, FileNotFoundError, ContentError, EmailDeliveryError) as exc:
        logger.error("RiseMail failed: %s", exc)
        return 1
    except Exception:
        logger.exception("Unexpected RiseMail error")
        return 1


if __name__ == "__main__":
    sys.exit(main())
