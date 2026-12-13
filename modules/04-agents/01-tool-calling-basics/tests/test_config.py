from __future__ import annotations

import pytest
from langchain_groq import ChatGroq

from tool_calling_basics.config import (
    DEFAULT_GROQ_MODEL,
    MissingSettingError,
    load_settings,
)
from tool_calling_basics.llm import build_llm


def test_missing_key_raises_helpful_error(clean_env, tmp_path):
    with pytest.raises(MissingSettingError, match=r"\.env\.example"):
        load_settings(tmp_path / ".env")


def test_reads_key_and_default_model_from_env_file(clean_env, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("GROQ_API_KEY=gsk_test\n")

    settings = load_settings(env_file)

    assert settings.groq_api_key == "gsk_test"
    assert settings.groq_model == DEFAULT_GROQ_MODEL


def test_environment_overrides_env_file(clean_env, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("GROQ_API_KEY=from_file\nGROQ_MODEL=file-model\n")
    clean_env.setenv("GROQ_MODEL", "env-model")

    assert load_settings(env_file).groq_model == "env-model"


def test_build_llm_uses_settings(clean_env, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("GROQ_API_KEY=gsk_test\nGROQ_MODEL=some/model\n")

    llm = build_llm(load_settings(env_file))

    assert isinstance(llm, ChatGroq)
    assert llm.model_name == "some/model"
    assert llm.temperature < 1e-6  # ChatGroq maps 0 to 1e-8
