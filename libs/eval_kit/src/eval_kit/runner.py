from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class EvalReport:
    scores: dict[str, float]
    n: int
    failures: list[dict] = field(default_factory=list)

    def passes(self, thresholds: dict[str, float]) -> bool:
        return all(self.scores.get(k, 0.0) >= v for k, v in thresholds.items())


def run_eval(
    dataset: list[dict],
    predict: Callable[[dict], str],
    metrics: dict[str, Callable[[str, str], float]],
    gold_key: str = "gold",
    fail_below: float = 0.5,
) -> EvalReport:
    """Run `predict` over a golden set and average each metric. Low scorers are kept for review."""
    totals = {name: 0.0 for name in metrics}
    failures: list[dict] = []
    for row in dataset:
        pred = predict(row)
        row_scores = {name: fn(pred, row[gold_key]) for name, fn in metrics.items()}
        for name, s in row_scores.items():
            totals[name] += s
        if min(row_scores.values()) < fail_below:
            failures.append({"row": row, "pred": pred, "scores": row_scores})
    n = len(dataset)
    return EvalReport({k: v / n for k, v in totals.items()} if n else {}, n, failures)
