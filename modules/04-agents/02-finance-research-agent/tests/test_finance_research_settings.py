from datetime import date

import pytest
from finance_research_agent import (
    DEFAULT_GROQ_MODEL,
    SYSTEM_PROMPT,
    MissingSettingError,
    build_system_prompt,
    load_settings,
)


def test_groq_key_is_required():
    for env in ({}, {"GROQ_API_KEY": "<your_groq_api_key>"}):
        with pytest.raises(MissingSettingError, match="GROQ_API_KEY"):
            load_settings(env)


def test_serpapi_key_is_optional_and_placeholders_count_as_missing():
    for value in ("", "  ", "<your_serpapi_api_key>"):
        settings = load_settings({"GROQ_API_KEY": "gsk_x", "SERPAPI_API_KEY": value})
        assert settings.serpapi_api_key is None and not settings.web_search_enabled
    assert load_settings({"GROQ_API_KEY": "gsk_x", "SERPAPI_API_KEY": "serp"}).web_search_enabled


def test_model_default():
    assert load_settings({"GROQ_API_KEY": "gsk_x"}).groq_model == DEFAULT_GROQ_MODEL


def test_system_prompt_keeps_the_rules_and_adds_the_date():
    prompt = build_system_prompt(date(2026, 12, 15))
    assert prompt.startswith(SYSTEM_PROMPT)
    assert prompt.endswith("Today's date is 2026-12-15.")
    assert "Never fabricate prices, ratios, or news." in prompt
    assert "Do not give buy/sell advice." in prompt
