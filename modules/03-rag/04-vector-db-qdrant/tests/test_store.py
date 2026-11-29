import numpy as np
import pytest
from qdrant_client import QdrantClient, models
from vectordb_lab import DOCUMENTS, HashingEncoder, VectorStore, build_filter

DIM = 8


@pytest.fixture
def loaded():
    enc = HashingEncoder(dim=DIM)
    store = VectorStore("t", dim=DIM)
    store.upsert(DOCUMENTS, enc.encode([d.text for d in DOCUMENTS]))
    return store, enc


def _queries(enc, n=40, seed=0):
    rng = np.random.default_rng(seed)
    return [rng.standard_normal(enc.dim) for _ in range(n)]


def _ids(hits):
    return sorted(h.id for h in hits)


def test_create_is_idempotent_and_keeps_data(loaded):
    store, _ = loaded
    again = VectorStore("t", dim=DIM, client=store.client)
    assert again.count() == len(DOCUMENTS)


def test_dimension_mismatch_is_rejected():
    client = QdrantClient(":memory:")
    VectorStore("t", dim=8, client=client)
    with pytest.raises(ValueError, match="dimension"):
        VectorStore("t", dim=16, client=client)


def test_upsert_twice_updates_instead_of_duplicating(loaded):
    store, enc = loaded
    store.upsert(DOCUMENTS, enc.encode([d.text for d in DOCUMENTS]))
    assert store.count() == len(DOCUMENTS)


def test_upsert_length_mismatch_raises():
    store = VectorStore("t", dim=DIM)
    with pytest.raises(ValueError):
        store.upsert(DOCUMENTS, np.zeros((2, DIM)))


def test_search_returns_k_sorted_by_score(loaded):
    store, enc = loaded
    hits = store.search(enc.encode(["anything"])[0], k=4)
    assert len(hits) == 4
    scores = [h.score for h in hits]
    assert scores == sorted(scores, reverse=True)


def test_score_threshold_excludes_low_scores():
    # Hand-built 2-D vectors: cosine scores against [1, 0] are 1.0, 0.0 and -1.0.
    store = VectorStore("t", dim=2)
    docs = [
        DOCUMENTS[0].__class__(1, "same", {}),
        DOCUMENTS[0].__class__(2, "orthogonal", {}),
        DOCUMENTS[0].__class__(3, "opposite", {}),
    ]
    store.upsert(docs, np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]]))
    hits = store.search(np.array([1.0, 0.0]), k=3, score_threshold=0.5)
    assert [h.text for h in hits] == ["same"]
    assert all(h.score >= 0.5 for h in hits)


def test_must_returns_only_matching_documents(loaded):
    store, enc = loaded
    flt = build_filter(must={"category": "technology"})
    for q in _queries(enc):
        hits = store.search(q, k=10, query_filter=flt)
        assert _ids(hits) == [3, 4]
        assert all(h.payload["category"] == "technology" for h in hits)


def test_must_conditions_are_anded(loaded):
    store, enc = loaded
    flt = build_filter(must={"category": "science", "role": "public"})
    hits = store.search(enc.encode(["astronomy and stars"])[0], k=10, query_filter=flt)
    assert _ids(hits) == [5]


def test_should_conditions_are_ored(loaded):
    store, enc = loaded
    flt = build_filter(should={"category": "animal", "role": "admin"})
    hits = store.search(enc.encode(["x"])[0], k=10, query_filter=flt)
    assert _ids(hits) == [1, 2, 3, 6]  # animals, plus admin docs


def test_must_not_excludes(loaded):
    store, enc = loaded
    flt = build_filter(must_not={"role": "admin"})
    hits = store.search(enc.encode(["x"])[0], k=10, query_filter=flt)
    assert _ids(hits) == [1, 2, 4, 5]


def test_any_of_list_value(loaded):
    store, enc = loaded
    flt = build_filter(must={"category": ["animal", "science"]})
    hits = store.search(enc.encode(["x"])[0], k=10, query_filter=flt)
    assert _ids(hits) == [1, 2, 5, 6]


def test_filter_matching_nothing_returns_empty(loaded):
    store, enc = loaded
    flt = build_filter(must={"category": "cooking"})
    assert store.search(enc.encode(["x"])[0], k=10, query_filter=flt) == []


def test_no_filter_returns_everything(loaded):
    store, enc = loaded
    assert len(store.search(enc.encode(["x"])[0], k=10, query_filter=build_filter())) == 6


def test_role_filter_never_leaks_admin_documents(loaded):
    store, enc = loaded
    flt = build_filter(must={"role": "public"})
    for q in _queries(enc, n=100, seed=7):
        for hit in store.search(q, k=10, query_filter=flt):
            assert hit.payload["role"] == "public"


def test_filtered_scores_match_unfiltered_scores(loaded):
    # Filtering must change WHICH documents come back, never the score of a document.
    store, enc = loaded
    q = enc.encode(["x"])[0]
    everything = {h.id: h.score for h in store.search(q, k=10)}
    filtered = store.search(q, k=10, query_filter=build_filter(must={"role": "public"}))
    for h in filtered:
        assert h.score == pytest.approx(everything[h.id])


def test_distance_is_fixed_at_creation():
    client = QdrantClient(":memory:")
    VectorStore("t", dim=4, distance=models.Distance.EUCLID, client=client)
    cfg = client.get_collection("t").config.params.vectors
    assert cfg.distance == models.Distance.EUCLID
