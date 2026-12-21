"""Offline tests: run the notebook with a fake LLM and scripted input."""

import importlib.util
import json
import re
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

NOTEBOOK = Path(__file__).resolve().parents[1] / "langgraph_101.ipynb"

# Answers to the input() prompts, in the order the notebook asks for them.
NOTEBOOK_INPUTS = ["123", "alice", "wrong", "secure_password"]


def code_cells() -> list[str]:
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    return ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]


class FakeGroqError(Exception):
    pass


class FakeChatGroq:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.prompts = []
        self.error = None

    def invoke(self, prompt):
        self.prompts.append(prompt)
        if self.error:
            raise self.error
        return SimpleNamespace(content="  a fake answer  ")


@pytest.fixture
def answers():
    return list(NOTEBOOK_INPUTS)


@pytest.fixture
def notebook(monkeypatch, tmp_path, answers):
    """The notebook's code cells, run in order as a single module."""
    pytest.importorskip("langgraph")

    fake_groq = ModuleType("langchain_groq")
    fake_groq.ChatGroq = FakeChatGroq
    fake_sdk = ModuleType("groq")
    fake_sdk.GroqError = FakeGroqError
    fake_dotenv = ModuleType("dotenv")
    fake_dotenv.load_dotenv = lambda: True

    script = tmp_path / "langgraph_101_notebook.py"
    script.write_text("\n\n".join(code_cells()), encoding="utf-8")
    spec = importlib.util.spec_from_file_location(script.stem, script)
    module = importlib.util.module_from_spec(spec)

    monkeypatch.setitem(sys.modules, "langchain_groq", fake_groq)
    monkeypatch.setitem(sys.modules, "groq", fake_sdk)
    monkeypatch.setitem(sys.modules, "dotenv", fake_dotenv)
    monkeypatch.setitem(sys.modules, module.__name__, module)
    monkeypatch.setattr("builtins.input", lambda _prompt="": answers.pop(0))

    spec.loader.exec_module(module)

    assert answers == []
    module.llm.prompts.clear()
    return module


def test_code_cells_compile():
    for number, source in enumerate(code_cells(), start=1):
        compile(source, f"code cell {number}", "exec")


def test_notebook_has_no_watsonx_code_or_api_key():
    source = "\n".join(code_cells()).lower()
    assert "watsonx" not in source
    assert "langchain_ibm" not in source
    assert not re.search(r"gsk_\w{10,}", NOTEBOOK.read_text(encoding="utf-8"))


def test_auth_workflow_accepts_valid_credentials(notebook):
    assert notebook.result["is_authenticated"] is True
    assert notebook.result["output"] == "Authentication successful! Welcome."


def test_auth_workflow_loops_until_password_is_correct(notebook, answers):
    answers.extend(["wrong", "still wrong", "secure_password"])

    result = notebook.app.invoke({"username": "test_user"})

    assert result["is_authenticated"] is True
    assert answers == []


def test_irrelevant_question_never_reaches_the_llm(notebook):
    result = notebook.qa_app.invoke({"question": "What is the weather today?"})

    assert result["context"] is None
    assert "enough context" in result["answer"]
    assert notebook.llm.prompts == []


def test_relevant_question_sends_context_to_the_llm(notebook):
    result = notebook.qa_app.invoke({"question": "What is LangGraph?"})

    assert result["answer"] == "a fake answer"
    assert len(notebook.llm.prompts) == 1
    assert result["context"] in notebook.llm.prompts[0]
    assert "What is LangGraph?" in notebook.llm.prompts[0]


def test_llm_failure_is_reported_in_the_answer(notebook):
    notebook.llm.error = FakeGroqError("rate limited")

    result = notebook.qa_app.invoke({"question": "What is LangGraph?"})

    assert result["answer"] == "An error occurred: rate limited"
