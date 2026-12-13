"""Settings loaded from a ``.env`` file, so nothing is typed in at runtime."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import find_dotenv, load_dotenv

DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


class MissingSettingError(RuntimeError):
    """Raised when a required setting is absent from the environment and ``.env``."""


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str = DEFAULT_GROQ_MODEL


def load_settings(env_file: str | Path | None = None) -> Settings:
    """Load settings from ``env_file`` (default: nearest ``.env``) and the process environment.

    Variables already set in the environment win over values in the file.
    """
    load_dotenv(env_file or find_dotenv(usecwd=True), override=False)

    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise MissingSettingError(
            "GROQ_API_KEY is not set. Copy .env.example to .env and add your Groq key "
            "(https://console.groq.com/keys)."
        )

    model = os.environ.get("GROQ_MODEL", "").strip() or DEFAULT_GROQ_MODEL
    return Settings(groq_api_key=api_key, groq_model=model)
