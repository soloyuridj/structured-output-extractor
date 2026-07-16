"""Runtime configuration, driven entirely by environment variables.

Nothing here imports the Anthropic SDK, so config can be read in tests and
in the UI without needing an API key present.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Anthropic
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    # Haiku is fast + cheap and more than capable for extraction. Override with
    # claude-sonnet-5 for harder documents.
    model: str = os.getenv("MODEL", "claude-haiku-4-5-20251001")
    max_tokens: int = int(os.getenv("MAX_TOKENS", "2048"))
    # Where extraction failures are appended (JSON Lines) for later analysis.
    failure_log: str = os.getenv("FAILURE_LOG", "logs/failures.jsonl")


settings = Settings()
