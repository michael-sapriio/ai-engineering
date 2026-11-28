import numpy as np
import pytest
from embeddings_lab import HashingEncoder, Recommender

ITEMS = {
    "A": "alpha text",
    "B": "beta text",
    "C": "gamma text",
    "D": "delta text",
}


def test_hashing_encoder_is_deterministic_and_shaped():
    enc = HashingEncoder(dim=32)
    v1, v2 = enc.encode(["same"]), enc.encode(["same"])
    assert v1.shape == (1, 32)
    assert np.allclose(v1, v2)


def test_recommender_excludes_self_and_returns_k():
    rec = Recommender(ITEMS, HashingEncoder())
    out = rec.recommend("A", k=2)
    assert len(out) == 2
    assert "A" not in [t for t, _ in out]


def test_duplicate_description_is_the_top_hit():
    items = {**ITEMS, "A-copy": ITEMS["A"]}
    top = Recommender(items, HashingEncoder()).recommend("A", k=1)[0]
    assert top == ("A-copy", 1.0)


def test_unknown_title_and_empty_items_raise():
    with pytest.raises(KeyError):
        Recommender(ITEMS, HashingEncoder()).recommend("nope")
    with pytest.raises(ValueError):
        Recommender({}, HashingEncoder())
