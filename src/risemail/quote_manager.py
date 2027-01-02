"""Daily quote loading and non-repeating selection for RiseMail."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from risemail.content_loader import ContentError, load_json_records

REQUIRED_QUOTE_FIELDS = ("id", "quote", "explanation", "action")


@dataclass(frozen=True)
class DailyQuote:
    """Represents one Daily Rise quote entry."""

    id: str
    quote: str
    author: str | None
    explanation: str
    action: str
    linkedin_post: str | None = None


def load_quotes(quotes_path: Path) -> list[DailyQuote]:
    """Load and validate daily quotes from a JSON file."""
    records = load_json_records(
        quotes_path,
        required_fields=REQUIRED_QUOTE_FIELDS,
        item_label="quote",
    )

    quotes: list[DailyQuote] = []
    for record in records:
        author_value = record.get("author")
        author = author_value.strip() if isinstance(author_value, str) and author_value.strip() else None
        quote_text = str(record["quote"]).strip()
        explanation = str(record["explanation"]).strip()
        action = str(record["action"]).strip()

        if not quote_text or not explanation or not action:
            raise ContentError(f"Quote '{record['id']}' has empty required text fields.")

        quotes.append(
            DailyQuote(
                id=record["id"].strip(),
                quote=quote_text,
                author=author,
                explanation=explanation,
                action=action,
            )
        )
    return quotes


def select_next_quote(
    quotes: list[DailyQuote],
    sent_quote_ids: list[str],
) -> tuple[DailyQuote, list[str]]:
    """Select the next quote without repetition, resetting once all are used."""
    if not quotes:
        raise ContentError("Cannot select a quote from an empty list.")

    sent_set = set(sent_quote_ids)
    remaining = [quote for quote in quotes if quote.id not in sent_set]

    if not remaining:
        # All quotes have been sent; start a fresh cycle.
        selected = quotes[0]
        return selected, [selected.id]

    selected = remaining[0]
    return selected, [*sent_quote_ids, selected.id]
