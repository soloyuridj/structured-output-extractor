"""Orchestration: pick a schema, call the model, validate, log failures.

This is the module the API and the UI both call. It is deliberately provider-
agnostic: pass any object with an ``.extract(...)`` method (the tests pass a
fake one) and it works without a network call.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Protocol

from pydantic import BaseModel, ValidationError

from .config import settings
from .schemas import SCHEMAS

logger = logging.getLogger("extractor")


class SupportsExtract(Protocol):
    def extract(self, *, text: str, json_schema: dict[str, Any],
                description: str, system: str) -> dict[str, Any]: ...


def _log_failure(schema_name: str, text: str, raw: Any, error: str) -> None:
    """Append a failure record as JSON Lines. These logs improve prompts over time."""
    try:
        os.makedirs(os.path.dirname(settings.failure_log) or ".", exist_ok=True)
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "schema": schema_name,
            "error": error,
            "raw": raw,
            "input_preview": text[:500],
        }
        with open(settings.failure_log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except OSError:  # logging must never break extraction
        logger.exception("Could not write failure log")


def extract(text: str, schema_name: str, extractor: SupportsExtract | None = None) -> BaseModel:
    """Extract ``text`` into the model registered under ``schema_name``.

    Returns a validated Pydantic model. Raises ``KeyError`` for an unknown
    schema, ``ValidationError`` if the model output fails validation (logged),
    or ``ExtractionError`` on an API/tool failure.
    """
    if schema_name not in SCHEMAS:
        raise KeyError(f"Unknown schema '{schema_name}'. Known: {list(SCHEMAS)}")
    if not text or not text.strip():
        raise ValueError("Input text is empty.")

    spec = SCHEMAS[schema_name]

    if extractor is None:  # lazy import keeps the SDK out of test/UI paths
        from .llm import ClaudeExtractor

        extractor = ClaudeExtractor()

    raw = extractor.extract(
        text=text,
        json_schema=spec.model.model_json_schema(),
        description=spec.description,
        system=spec.system,
    )

    try:
        return spec.model.model_validate(raw)
    except ValidationError as exc:
        _log_failure(schema_name, text, raw, error=str(exc))
        raise
