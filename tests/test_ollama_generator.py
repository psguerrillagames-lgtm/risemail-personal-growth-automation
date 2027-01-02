"""Unit tests for the optional local Ollama quote generator."""

import json
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from risemail.ollama_generator import (
    OllamaGenerationError,
    generate_daily_quote_with_ollama,
)


def _mock_urlopen_response(payload: dict[str, object]) -> MagicMock:
    mock_resp = MagicMock()
    mock_resp.read.return_value = json.dumps(payload).encode("utf-8")
    mock_resp.__enter__.return_value = mock_resp
    mock_resp.__exit__.return_value = False
    return mock_resp


def test_generate_daily_quote_with_ollama_parses_valid_json() -> None:
    model_json = json.dumps(
        {
            "quote": "Tiny steps each morning quietly build extraordinary years.",
            "author": "RiseMail Original",
            "explanation": "Small daily progress compounds faster than rare bursts of effort.",
            "action": "Spend 10 focused minutes on your top goal before checking messages.",
            "linkedin_post": "Consistency beats intensity.\n\nWhat is one 10-minute habit you are protecting today?\n\n#Growth #Consistency",
        }
    )

    with patch(
        "risemail.ollama_generator.urllib.request.urlopen",
        return_value=_mock_urlopen_response({"response": model_json}),
    ):
        quote = generate_daily_quote_with_ollama(model="llama3.2:3b", quote_id="o-test")

    assert quote.id == "o-test"
    assert "Tiny steps" in quote.quote
    assert quote.linkedin_post is not None
    assert "#Growth" in quote.linkedin_post


def test_generate_daily_quote_with_ollama_handles_connection_error() -> None:
    with patch(
        "risemail.ollama_generator.urllib.request.urlopen",
        side_effect=urllib.error.URLError("connection refused"),
    ):
        with pytest.raises(OllamaGenerationError):
            generate_daily_quote_with_ollama()


def test_generate_daily_quote_with_ollama_rejects_bad_json() -> None:
    with patch(
        "risemail.ollama_generator.urllib.request.urlopen",
        return_value=_mock_urlopen_response({"response": "not valid json"}),
    ):
        with pytest.raises(OllamaGenerationError):
            generate_daily_quote_with_ollama()
