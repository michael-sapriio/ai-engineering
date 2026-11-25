from eval_kit import exact_match, f1_token, mrr, recall_at_k, run_eval


def test_metrics():
    assert exact_match(" Yes ", "yes") == 1.0
    assert f1_token("the cat sat", "the cat") > 0.7
    assert recall_at_k(["a", "b", "c"], {"a", "c"}, k=2) == 0.5
    assert mrr(["x", "a"], {"a"}) == 0.5


def test_runner_flags_failures():
    data = [{"q": "1", "gold": "a"}, {"q": "2", "gold": "b"}]
    report = run_eval(data, lambda r: "a", {"em": exact_match})
    assert report.scores["em"] == 0.5
    assert len(report.failures) == 1
    assert report.passes({"em": 0.5})
