import json
from pathlib import Path

import pytest
from llm_client import LLMResponse
from rag_anatomy import (
    ABSTAIN_MESSAGE,
    SYSTEM_PROMPT,
    BagOfWordsEncoder,
    Retriever,
    answer_question,
    chunk_by_section,
)

DATA = Path(__file__).parent.parent / "data"
TEXT = (DATA / "northwind_policies.md").read_text(encoding="utf-8")
QUESTIONS = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))


class FakeLLM:
    def __init__(self, text: str = "stub answer") -> None:
        self.text = text
        self.calls: list[list] = []

    def chat(self, messages, **kwargs):
        self.calls.append(messages)
        return LLMResponse(text=self.text, model="fake", latency_s=0.0)


@pytest.fixture(scope="module")
def retriever():
    chunks = chunk_by_section(TEXT, size=60, overlap=10)
    encoder = BagOfWordsEncoder().fit([c.text for c in chunks])
    return Retriever.from_chunks(chunks, encoder)


@pytest.mark.parametrize("item", QUESTIONS, ids=[q["question"][:40] for q in QUESTIONS])
def test_retrieval_plumbing_finds_the_obvious_section(retriever, item):
    # A plumbing check with a word-overlap encoder, NOT a retrieval-quality claim.
    hits = retriever.retrieve(item["question"], k=3)
    assert item["expected_section"] in {h.chunk.section for h in hits}
    assert item["must_contain"].lower() in " ".join(h.chunk.text for h in hits).lower()


def test_answer_passes_numbered_sources_with_sections_to_the_llm(retriever):
    llm = FakeLLM("the answer")
    result = answer_question("How many days of annual leave?", retriever, llm, top_k=3)
    assert result.answer == "the answer" and not result.abstained
    assert len(result.hits) == 3
    system, user = llm.calls[0]
    assert system.content == SYSTEM_PROMPT
    assert "[Source 1] (" in user.content and "[Source 3] (" in user.content
    assert "Question: How many days of annual leave?" in user.content


def test_citable_sections_are_available_on_every_hit(retriever):
    result = answer_question("home office stipend", retriever, FakeLLM())
    assert all(h.chunk.section for h in result.hits)


def test_weak_match_abstains_without_calling_the_llm(retriever):
    llm = FakeLLM()
    result = answer_question("quantum chromodynamics lattice", retriever, llm, min_score=0.1)
    assert result.abstained and result.answer == ABSTAIN_MESSAGE
    assert llm.calls == []


def test_gate_is_off_by_default_so_the_llm_always_sees_top_k(retriever):
    llm = FakeLLM()
    result = answer_question("quantum chromodynamics lattice", retriever, llm)
    assert not result.abstained and len(llm.calls) == 1


def test_result_type_is_consistent_for_empty_index():
    empty = Retriever.from_chunks([], BagOfWordsEncoder().fit(["x"]))
    result = answer_question("anything", empty, FakeLLM())
    assert result.abstained and result.hits == []
