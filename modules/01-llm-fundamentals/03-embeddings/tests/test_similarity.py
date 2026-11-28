import numpy as np
import pytest
from embeddings_lab import cosine_matrix, dot_matrix, l2_distance_matrix, normalize, top_k


def test_normalize_gives_unit_norm_and_handles_zero_vector():
    x = np.array([[3.0, 4.0], [0.0, 0.0]])
    out = normalize(x)
    assert np.allclose(np.linalg.norm(out[0]), 1.0)
    assert np.allclose(out[1], 0.0)  # no NaN


def test_cosine_equals_dot_after_normalisation():
    rng = np.random.default_rng(0)
    a, b = rng.standard_normal((4, 16)), rng.standard_normal((5, 16))
    assert np.allclose(cosine_matrix(a, b), dot_matrix(normalize(a), normalize(b)))


def test_cosine_ignores_vector_length():
    v = np.array([[1.0, 2.0, 3.0]])
    assert np.allclose(cosine_matrix(v, v * 10.0), 1.0)


def test_cosine_matches_scipy_style_reference():
    a, b = np.array([[1.0, 0.0]]), np.array([[1.0, 1.0]])
    assert np.isclose(cosine_matrix(a, b)[0, 0], 1 / np.sqrt(2))


def test_l2_distance_known_value():
    assert np.isclose(l2_distance_matrix(np.array([[0.0, 0.0]]), np.array([[3.0, 4.0]]))[0, 0], 5.0)


def test_unit_vectors_l2_and_cosine_are_monotonic_opposites():
    # For unit vectors: ||a-b||^2 = 2 - 2*cos(a,b), so ranking by either metric is identical.
    rng = np.random.default_rng(1)
    a, b = normalize(rng.standard_normal((1, 8))), normalize(rng.standard_normal((6, 8)))
    by_cos = np.argsort(-cosine_matrix(a, b)[0])
    by_l2 = np.argsort(l2_distance_matrix(a, b)[0])
    assert list(by_cos) == list(by_l2)


def test_top_k_orders_and_excludes():
    m = np.array([[1.0, 0.0], [0.9, 0.1], [0.0, 1.0]])
    hits = top_k(m[0], m, k=2, exclude=0)
    assert [i for i, _ in hits] == [1, 2]
    assert hits[0][1] > hits[1][1]


def test_top_k_rejects_bad_k():
    with pytest.raises(ValueError):
        top_k(np.ones(3), np.ones((2, 3)), k=0)
