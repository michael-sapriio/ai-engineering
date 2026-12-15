"""Settings come from environment variables, filled from a `.env` file, never typed in at runtime.

`load_settings` is pure: it reads a mapping (the process environment by default), so it can be
tested without a `.env` file. `load_env_file` is the only part that needs `python-dotenv`.
`GROQ_API_KEY` is required; `SERPAPI_API_KEY` is optional (without it, Google News search
reports itself unavailable and the other tools still work).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


class MissingSettingError(RuntimeError):
    """A required setting is missing from the environment."""


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str = DEFAULT_GROQ_MODEL
    serpapi_api_key: str | None = None

    @property
    def web_search_enabled(self) -> bool:
        return self.serpapi_api_key is not None


def _optional(env: Mapping[str, str], name: str) -> str | None:
    value = env.get(name, "").strip()
    return None if not value or value.startswith("<") else value


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    api_key = env.get("GROQ_API_KEY", "").strip()
    if not api_key or api_key.startswith("<"):
        raise MissingSettingError(
            "GROQ_API_KEY is not set. Copy notebooks/.env.example to notebooks/.env and add "
            "your key from https://console.groq.com/keys."
        )
    return Settings(
        groq_api_key=api_key,
        groq_model=_optional(env, "GROQ_MODEL") or DEFAULT_GROQ_MODEL,
        serpapi_api_key=_optional(env, "SERPAPI_API_KEY"),
    )


def find_env_file(start: Path | None = None) -> Path | None:
    """`.env` in the working directory, else `notebooks/.env` below it."""
    start = Path.cwd() if start is None else start
    for candidate in (start / ".env", start / "notebooks" / ".env"):
        if candidate.is_file():
            return candidate
    return None


def load_env_file(path: Path | None = None) -> Path | None:
    """Copy values from a `.env` file into the environment. Existing variables win."""
    from dotenv import load_dotenv

    path = path or find_env_file()
    if path is not None:
        load_dotenv(path, override=False)
    return path
