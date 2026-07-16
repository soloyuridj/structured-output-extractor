"""LLM provider layer.

We force the model to call a single "record_extraction" tool whose
``input_schema`` *is* the target JSON schema. Claude then has no way to reply
with prose — it must produce arguments shaped like our schema. This is the
Claude equivalent of OpenAI's native structured outputs, and it means Pydantic
receives an object that is already the right shape before it validates it.

The class is intentionally small and behind a plain method so a second provider
(OpenAI, Gemini, ...) could be dropped in without touching the extractor.
"""
from __future__ import annotations

from typing import Any

import anthropic

from .config import settings


class ExtractionError(RuntimeError):
    """Raised when the model fails to return usable structured data."""


class ClaudeExtractor:
    """Extracts structured data using Claude tool-use."""

    TOOL_NAME = "record_extraction"

    def __init__(self, model: str | None = None, api_key: str | None = None) -> None:
        key = api_key or settings.anthropic_api_key
        if not key:
            raise ExtractionError(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        self.client = anthropic.Anthropic(api_key=key)
        self.model = model or settings.model

    def extract(
        self,
        *,
        text: str,
        json_schema: dict[str, Any],
        description: str,
        system: str,
    ) -> dict[str, Any]:
        """Return the raw (unvalidated) dict the model produced."""
        tool = {
            "name": self.TOOL_NAME,
            "description": description,
            "input_schema": json_schema,
        }
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=settings.max_tokens,
                system=system,
                tools=[tool],
                tool_choice={"type": "tool", "name": self.TOOL_NAME},
                messages=[{"role": "user", "content": text}],
            )
        except anthropic.APIError as exc:  # network, auth, rate limit, ...
            raise ExtractionError(f"Claude API call failed: {exc}") from exc

        for block in response.content:
            if block.type == "tool_use" and block.name == self.TOOL_NAME:
                return dict(block.input)

        raise ExtractionError("Model did not return the expected tool call.")
