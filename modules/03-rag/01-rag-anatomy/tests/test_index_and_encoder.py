import numpy as np
import pytest
from rag_anatomy import BagOfWordsEncoder, Chunk, InMemoryIndex


def _fitted(*texts):
    return BagOfWordsEncoder().fit(texts)


def test_encoder_is_deterministic_and_shaped():
    enc = _fitted("annual leave days", "laptop rules")
    a, b = enc.encode(["annual leave days"]), enc.encode(["annual leave days"])
    assert a.shape == (1, enc.dim)
    assert np.array_equal(a, b)


def test_stopwords_and_plurals_are_ignored():
    enc = _fitted("the leave leaves")
    assert np.array_equal(enc.encode(["the leave"]), enc.encode(["leave"]))
    assert np.array_equal(enc.encode(["leaves"]), enc.encode(["leave"]))


def test_unseen_words_become_a_zero_vector():
    enc = _fitted("annual leave")
    assert not enc.encode(["quantum lattice"]).any()


def test_encode_before_fit_raises():
    with pytest.raises(RuntimeError, match="fit"):
        BagOfWordsEncoder().encode(["x"])


def test_overlapping_text_scores_higher_than_unrelated_text():
    chunks = [Chunk(0, "annual leave policy"), Chunk(1, "laptop encryption rules")]
    enc = _fitted(*[c.text for c in chunks])
    index = InMemoryIndex()
    index.add(chunks, enc.encode([c.text for c in chunks]))
    hits = index.search(enc.encode(["how much annual leave"])[0], k=2)
    assert hits[0].chunk.index == 0
    assert hits[0].score > hits[1].score


def test_search_respects_k_and_sorts_descending():
    chunks = [Chunk(i, t) for i, t in enumerate(["red car", "red bus red", "blue boat"])]
    enc = _fitted(*[c.text for c in chunks])
    index = InMemoryIndex()
    index.add(chunks, enc.encode([c.text for c in chunks]))
    hits = index.search(enc.encode(["red"])[0], k=2)
    assert len(hits) == 2
    assert hits[0].score >= hits[1].score


def test_empty_index_and_bad_k_return_nothing():
    index = InMemoryIndex()
    assert index.search(np.ones(8), k=3) == []
    index.add([Chunk(0, "x")], np.ones((1, 8)))
    assert index.search(np.ones(8), k=0) == []


def test_add_rejects_length_mismatch():
    with pytest.raises(ValueError):
        InMemoryIndex().add([Chunk(0, "x")], np.ones((2, 8)))
