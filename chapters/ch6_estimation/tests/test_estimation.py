import numpy as np
import pytest
from scipy import stats

from chapters.ch6_estimation.demo import (
    coverage_experiment,
    numerical_discrete_mle,
    numerical_normal_mle,
    regression_example,
)
from chapters.ch6_estimation.src.estimation import (
    beta_bernoulli_map,
    categorical_mle,
    mean_interval,
    normal_mle,
    ols_line,
    ols_normal,
    poisson_mle,
    proportion_interval,
    sample_summary,
    variance_interval,
    vector_summary,
)


def test_statistics_frequency_and_vector():
    sample = [5, 5, 15, 15, 15, 25]
    for summary in (sample_summary(sample), sample_summary([5, 15, 25], [2, 3, 1])):
        assert summary.mean == np.mean(sample)
        assert summary.variance == pytest.approx(np.var(sample))
        assert summary.corrected_variance == pytest.approx(np.var(sample, ddof=1))
        np.testing.assert_allclose(summary.relative_frequencies, [2/6, 3/6, 1/6])
    data = [[0, 2], [3, 5], [4, 7]]
    mean, cov = vector_summary(data)
    np.testing.assert_allclose(mean, np.mean(data, axis=0))
    np.testing.assert_allclose(cov, np.cov(data, rowvar=False))


def test_intervals_against_scipy():
    x = [1, 3, 3, 5, 6]
    sample_mean = np.mean(x)
    se = stats.sem(x)
    np.testing.assert_allclose(mean_interval(x), stats.t.interval(0.95, 4, loc=sample_mean, scale=se))
    np.testing.assert_allclose(mean_interval(x, sigma=2),
                               stats.norm.interval(0.95, loc=sample_mean, scale=2/np.sqrt(5)))
    np.testing.assert_allclose(mean_interval(x, side="lower"),
                               [sample_mean - stats.t.ppf(0.95, 4) * se, np.inf])
    np.testing.assert_allclose(mean_interval(x, side="upper"),
                               [-np.inf, sample_mean + stats.t.ppf(0.95, 4) * se])
    np.testing.assert_allclose(proportion_interval(7, 10),
                               stats.binomtest(7, 10).proportion_ci(method="wilson"))
    np.testing.assert_allclose(proportion_interval(0, 10, side="upper"),
                               stats.binomtest(0, 10, alternative="less").proportion_ci(method="wilson"))
    sum_of_squares = np.var(x, ddof=1) * 4
    np.testing.assert_allclose(variance_interval(x), sum_of_squares / stats.chi2.ppf([0.975, 0.025], 4))
    assert variance_interval(x, side="lower") == pytest.approx((sum_of_squares / stats.chi2.ppf(0.95, 4), np.inf))
    assert variance_interval(x, side="upper") == pytest.approx((0, sum_of_squares / stats.chi2.ppf(0.05, 4)))


def test_coverage_and_bias():
    coverages, biased, corrected = coverage_experiment()
    assert all(abs(value - 0.95) < 0.025 for value in coverages.values())
    assert corrected == pytest.approx(4, abs=0.03)
    assert biased == pytest.approx(4 * 23 / 24, abs=0.03)


def test_regression_against_lstsq_and_ridge_normal_equation():
    x, y, penalty, mle, map_, gradient = regression_example()
    line = np.polyfit(x[:, 1], y, deg=1)
    np.testing.assert_allclose(ols_line(x[:, 1], y), line[::-1])
    np.testing.assert_allclose(mle, np.linalg.lstsq(x, y, rcond=None)[0])
    np.testing.assert_allclose(map_, np.linalg.solve(x.T @ x + penalty * np.eye(3), x.T @ y))
    assert np.linalg.norm(gradient) < 1e-10
    with pytest.raises(ValueError, match="rank deficient"):
        ols_normal([[1, 2], [2, 4]], [1, 2])


def test_numerical_mle_accepts_a_one_dimensional_sample():
    sample = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    mean, cov = numerical_normal_mle(sample)
    np.testing.assert_allclose(mean, [2.0], atol=1e-6)
    np.testing.assert_allclose(cov, [[2.0]], atol=1e-6)


def test_mle_against_numerical_likelihood_and_scipy():
    rng = np.random.default_rng(67)
    data = rng.multivariate_normal([1, -1], [[1.2, 0.2], [0.2, 0.8]], 150)
    mean, sigma = stats.norm.fit(data[:, 0])
    np.testing.assert_allclose(normal_mle(data[:, 0]), [mean, sigma**2])
    analytical = vector_summary(data, corrected=False)
    numerical = numerical_normal_mle(data)
    for expected, actual in zip(analytical, numerical):
        np.testing.assert_allclose(actual, expected, atol=1e-6)
    counts, sample = [4, 8, 12], [0, 1, 2, 2, 5]
    probabilities, rate = numerical_discrete_mle(counts, sample)
    np.testing.assert_allclose(probabilities, categorical_mle(counts), atol=1e-6)
    assert rate == pytest.approx(poisson_mle(sample), abs=1e-6)
    assert poisson_mle([0, 0]) == 0
    np.testing.assert_array_equal(categorical_mle([0, 2]), [0, 1])


@pytest.mark.parametrize("args, modes", [
    ((4, 5, 3, 3), (2/3,)), ((0, 3, 1, 1), (0,)), ((3, 3, 1, 1), (1,)),
    ((0, 0, 0.5, 0.5), (0, 1)), ((0, 0, 1, 1), ()),
])
def test_map_interior_boundary_and_nonunique(args, modes):
    assert beta_bernoulli_map(*args) == pytest.approx(modes)
