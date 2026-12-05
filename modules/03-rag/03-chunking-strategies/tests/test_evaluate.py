from dataclasses import dataclass

from chunking_lab import contains_fact, evaluate_retrieval, normalise
from chunking_lab.evaluate import Question


@dataclass(frozen=True)
class Shown:
    shown: str


def test_normalise_and_contains_fact_ignore_case_and_whitespace():
    assert normalise("  A \n b\tC ") == "a b c"
    assert contains_fact("The Limit is\n 160   USD.", "limit is 160 usd")
    assert not contains_fact("The limit is 150 USD", "160 USD")


def test_metrics_rank_miss_and_context_size():
    qs = [Question("q1", "alpha fact"), Question("q2", "beta fact"), Question("q3", "gamma fact")]
    results = {
        "q1": [Shown("alpha fact here"), Shown("other")],  # hit at rank 1
        "q2": [Shown("other words"), Shown("beta fact here")],  # hit at rank 2
        "q3": [Shown("nothing"), Shown("nothing")],  # miss
    }
    m = evaluate_retrieval(lambda q, k: results[q][:k], qs, k=2)
    assert m["hit_at_1"] == 1 and m["hit_at_k"] == 2
    assert abs(m["mrr"] - (1.0 + 0.5 + 0.0) / 3) < 1e-9
    assert m["misses"] == ("q3",)
    assert m["mean_context_words"] == (3 + 1 + 3 + 2 + 1 + 1) / 3


def test_k_limits_what_counts_as_a_hit():
    qs = [Question("q", "needle")]
    m = evaluate_retrieval(lambda q, k: [Shown("hay"), Shown("needle")][:k], qs, k=1)
    assert m["hit_at_k"] == 0 and m["misses"] == ("q",)
