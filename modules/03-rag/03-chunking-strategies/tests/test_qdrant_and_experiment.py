import json
from pathlib import Path

import pytest
from chunking_lab import (
    BagOfWordsEncoder,
    Chunk,
    Question,
    chunk_fixed_words,
    chunk_sections,
    chunk_sentence_window,
    format_table,
    get_client,
    index_chunks,
    run_experiment,
    search_chunks,
    split_sentences,
)
from qdrant_client import QdrantClient

DATA = Path(__file__).parent.parent / "data"
TEXT = (DATA / "northwind_ops_handbook.md").read_text(encoding="utf-8")
RAW_QUESTIONS = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
QUESTIONS = [Question(**q) for q in RAW_QUESTIONS]


def test_get_client_falls_back_to_local_mode_when_no_server_answers():
    client, mode = get_client(url="http://127.0.0.1:1", fallback=":memory:", timeout=1)
    assert "local mode" in mode
    assert client.get_collections().collections == []


def test_index_and_search_round_trip_returns_text_context_and_section():
    chunks = [
        Chunk(0, "annual leave policy", section="Leave", context="LEAVE CONTEXT"),
        Chunk(1, "laptop encryption rules", section="Security"),
    ]
    enc = BagOfWordsEncoder().fit([c.text for c in chunks])
    client = QdrantClient(":memory:")
    assert index_chunks(client, "t", chunks, enc) == 2
    top = search_chunks(client, "t", enc, "how much annual leave", k=1)[0]
    assert (top.id, top.section, top.shown) == (0, "Leave", "LEAVE CONTEXT")
    assert search_chunks(client, "t", enc, "laptop", k=1)[0].shown == "laptop encryption rules"


def test_reindexing_replaces_the_collection_instead_of_duplicating():
    enc = BagOfWordsEncoder().fit(["alpha beta"])
    client = QdrantClient(":memory:")
    index_chunks(client, "t", [Chunk(0, "alpha"), Chunk(1, "beta")], enc)
    index_chunks(client, "t", [Chunk(0, "alpha")], enc)
    assert client.count("t", exact=True).count == 1


def test_index_rejects_empty_chunk_list():
    with pytest.raises(ValueError):
        index_chunks(QdrantClient(":memory:"), "t", [], BagOfWordsEncoder().fit(["x"]))


def test_golden_set_facts_exist_in_the_corpus():
    from chunking_lab import contains_fact

    assert len(QUESTIONS) == 19
    assert all(contains_fact(TEXT, q.fact) for q in QUESTIONS)


@pytest.fixture(scope="module")
def experiment():
    enc = BagOfWordsEncoder().fit(split_sentences(TEXT))
    strategies = {
        "whole_document": [Chunk(0, TEXT)],
        "fixed_70": chunk_fixed_words(TEXT, 70),
        "sections_60": chunk_sections(TEXT, 60),
        "sentence_window_1": chunk_sentence_window(TEXT, 1),
    }
    return run_experiment(strategies, QUESTIONS, enc, QdrantClient(":memory:"), k=3)


def test_every_strategy_is_scored_on_every_question_with_consistent_counts(experiment):
    assert [r.name for r in experiment] == [
        "whole_document",
        "fixed_70",
        "sections_60",
        "sentence_window_1",
    ]
    for r in experiment:
        assert r.n_questions == len(QUESTIONS)
        assert 0 <= r.hit_at_1 <= r.hit_at_k <= r.n_questions
        assert 0.0 <= r.mrr <= 1.0
        assert len(r.misses) == r.n_questions - r.hit_at_k


def test_metric_sanity_a_single_whole_document_chunk_always_contains_the_fact(experiment):
    whole = experiment[0]
    assert whole.hit_at_1 == whole.n_questions and whole.mrr == 1.0


def test_returning_more_context_costs_more_words(experiment):
    by_name = {r.name: r for r in experiment}
    assert by_name["whole_document"].mean_context_words > by_name["fixed_70"].mean_context_words


def test_table_lists_every_strategy_with_counts_not_percentages(experiment):
    table = format_table(experiment, k=3)
    assert all(r.name in table for r in experiment)
    assert f"/{len(QUESTIONS)}" in table and "%" not in table
