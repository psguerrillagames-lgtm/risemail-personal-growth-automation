"""Optional local Ollama quote generator with LinkedIn-ready post drafts."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from risemail.quote_manager import DailyQuote

DEFAULT_OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_OLLAMA_MODEL = "llama3.2:3b"


class OllamaGenerationError(RuntimeError):
    """Raised when local Ollama cannot be reached or returns invalid output."""


def _build_prompt(topic: str | None = None) -> str:
    theme = topic.strip() if topic and topic.strip() else "personal growth, focus, and consistency"
    return (
        f"Generate one fresh, original motivational thought about {theme}. "
        "Return ONLY valid JSON with these exact string keys: "
        '"quote", "author", "explanation", "action", "linkedin_post". '
        "Keep 'quote' under 22 words, 'explanation' to 1-2 encouraging sentences, "
        "'action' to one small practical step for today, and 'linkedin_post' to a "
        "short, clean LinkedIn post (3-5 lines) with 2-3 relevant hashtags."
    )


def _parse_quote_json(raw_text: str, quote_id: str) -> DailyQuote:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").removeprefix("json").strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise OllamaGenerationError(f"Ollama did not return valid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise OllamaGenerationError("Ollama JSON output must be an object.")

    quote_text = str(data.get("quote", "")).strip()
    explanation = str(data.get("explanation", "")).strip()
    action = str(data.get("action", "")).strip()
    author_raw = str(data.get("author", "")).strip()
    linkedin_raw = str(data.get("linkedin_post", "")).strip()

    if not quote_text or not explanation or not action:
        raise OllamaGenerationError("Ollama JSON is missing required quote fields.")

    return DailyQuote(
        id=quote_id,
        quote=quote_text,
        author=author_raw or "RiseMail Original",
        explanation=explanation,
        action=action,
        linkedin_post=linkedin_raw or None,
    )


def generate_daily_quote_with_ollama(
    model: str = DEFAULT_OLLAMA_MODEL,
    api_url: str = DEFAULT_OLLAMA_URL,
    topic: str | None = None,
    timeout_seconds: int = 60,
    quote_id: str = "ollama-daily",
    num_gpu: int | None = 0,
) -> DailyQuote:
    """Call a local Ollama instance to generate a fresh DailyQuote."""
    payload: dict[str, Any] = {
        "model": model,
        "prompt": _build_prompt(topic),
        "stream": False,
        "format": "json",
    }
    if num_gpu is not None:
        payload["options"] = {"num_gpu": num_gpu}
    request = urllib.request.Request(
        api_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise OllamaGenerationError(f"Could not connect to Ollama at {api_url}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise OllamaGenerationError(f"Invalid response wrapper from Ollama: {exc}") from exc

    raw_output = body.get("response")
    if not isinstance(raw_output, str) or not raw_output.strip():
        raise OllamaGenerationError("Ollama returned an empty response.")

    return _parse_quote_json(raw_output, quote_id=quote_id)
