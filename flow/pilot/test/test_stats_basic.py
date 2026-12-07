import numpy as np
import pytest

from stats_basic import mean, variance, variance_naive

X0 = [2, 4, 4, 4, 5, 5, 7, 9]


def test_hand_example():
    assert mean(X0) == pytest.approx(5.0)
    assert variance(X0, ddof=0) == pytest.approx(4.0)
    assert variance(X0, ddof=1) == pytest.approx(32 / 7)


@pytest.mark.parametrize("ddof", [0, 1])
def test_vs_numpy_random(ddof):
    rng = np.random.default_rng(42)
    x = rng.normal(3.0, 2.0, size=1000)
    assert mean(x) == pytest.approx(np.mean(x), rel=1e-12)
    assert variance(x, ddof) == pytest.approx(np.var(x, ddof=ddof), rel=1e-10)


def test_shift_invariance_and_scaling():
    rng = np.random.default_rng(42)
    x = rng.normal(size=200)
    assert variance(x + 1e6) == pytest.approx(variance(x), rel=1e-6)
    assert variance(3 * x) == pytest.approx(9 * variance(x), rel=1e-10)


def test_ddof_relation():
    x = np.random.default_rng(1).normal(size=50)
    assert variance(x, 1) == pytest.approx(variance(x, 0) * 50 / 49, rel=1e-12)


def test_edge_cases():
    assert variance([7.0], ddof=0) == 0.0
    with pytest.raises(ValueError):
        variance([7.0], ddof=1)
    with pytest.raises(ValueError):
        mean([])
    with pytest.raises(ValueError):
        variance([1.0, float("nan")])
    with pytest.raises(ValueError):
        mean([[1, 2], [3, 4]])


def test_regression_large_mean_stability():
    rng = np.random.default_rng(42)
    x = 1e9 + rng.normal(0.0, 1.0, size=1000)
    ref = np.var(x)
    assert variance(x) == pytest.approx(ref, rel=1e-6)


def test_naive_formula_is_actually_wrong_here():
    """Chứng minh bản ngây thơ sai (để giữ làm bằng chứng cho rủi ro R3)."""
    rng = np.random.default_rng(42)
    x = 1e9 + rng.normal(0.0, 1.0, size=1000)
    rel_err = abs(variance_naive(x) - np.var(x)) / np.var(x)
    assert rel_err > 1e-3

