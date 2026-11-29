from qdrant_client import models
from vectordb_lab import build_filter


def test_no_conditions_means_no_filter():
    assert build_filter() is None
    assert build_filter(must={}, should=None, must_not={}) is None


def test_must_exact_match():
    f = build_filter(must={"category": "technology"})
    assert f.must == [
        models.FieldCondition(key="category", match=models.MatchValue(value="technology"))
    ]
    assert f.should is None and f.must_not is None


def test_list_value_means_any_of():
    f = build_filter(must={"category": ["animal", "science"]})
    assert f.must[0].match == models.MatchAny(any=["animal", "science"])


def test_each_group_lands_in_its_own_field():
    f = build_filter(must={"a": 1}, should={"b": 2}, must_not={"c": 3})
    assert [c.key for c in f.must] == ["a"]
    assert [c.key for c in f.should] == ["b"]
    assert [c.key for c in f.must_not] == ["c"]
