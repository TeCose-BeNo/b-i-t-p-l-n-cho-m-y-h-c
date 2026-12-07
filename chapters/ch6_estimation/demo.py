"""Run from the repository root with python -m chapters.ch6_estimation.demo."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import logsumexp
from scipy.stats import chi2, norm, t

from chapters.ch5_optimization.src.optimization import gradient_descent

from .src.estimation import (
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


def coverage_experiment(repetitions=20_000, seed=6):
    """Evaluate each interval's coverage and the two variance estimators."""
    rng = np.random.default_rng(seed)
    n, mu, sigma, p = 24, 3.0, 2.0, 0.35
    normal_samples = rng.normal(mu, sigma, (repetitions, n))
    means = normal_samples.mean(axis=1)
    variances = normal_samples.var(axis=1, ddof=1)
    counts = rng.binomial(n, p, repetitions)
    results = {}
    for side in ("two-sided", "lower", "upper"):
        alpha = 0.025 if side == "two-sided" else 0.05
        for name, quantile, scales in (
            ("normal", norm.isf(alpha), sigma / np.sqrt(n)),
            ("student", t.isf(alpha, n - 1), np.sqrt(variances / n)),
        ):
            bounds = (means - quantile * scales if side != "upper" else -np.inf,
                      means + quantile * scales if side != "lower" else np.inf)
            results[name, side] = np.mean((bounds[0] <= mu) & (mu <= bounds[1]))
        bounds = ((n - 1) * variances / chi2.isf(alpha, n - 1) if side != "upper" else 0,
                  (n - 1) * variances / chi2.ppf(alpha, n - 1) if side != "lower" else np.inf)
        results["variance", side] = np.mean((bounds[0] <= sigma**2) & (sigma**2 <= bounds[1]))
        # Evaluate the implemented Wilson interval once per distinct count.
        wilson = np.array([proportion_interval(k, n, side=side) for k in range(n + 1)])
        bounds = wilson[counts]
        results["wilson", side] = np.mean((bounds[:, 0] <= p) & (p <= bounds[:, 1]))
    return results, variances.mean() * (n - 1) / n, variances.mean()


def numerical_normal_mle(sample):
    """Minimize Gaussian negative log-likelihood using a symmetric precision matrix."""
    data = np.asarray(sample, dtype=float)
    if data.ndim == 1:
        data = data[:, None]
    if data.ndim != 2 or not np.all(np.isfinite(data)) or len(data) <= data.shape[1]:
        raise ValueError("Gaussian likelihood requires enough finite samples")
    if np.linalg.matrix_rank(data - data.mean(axis=0)) < data.shape[1]:
        raise ValueError("Gaussian likelihood requires nonsingular sample covariance")
    dimensions = data.shape[1]

    def unpack(params):
        precision = params[dimensions:].reshape(dimensions, dimensions)
        return params[:dimensions], precision

    def objective(params):
        mean, precision = unpack(params)
        try:
            factor = np.linalg.cholesky(precision)
        except np.linalg.LinAlgError:
            return np.inf
        centered = data - mean
        return np.mean(np.sum((centered @ precision) * centered, axis=1)) / 2 - np.log(
            np.diag(factor)
        ).sum()

    def gradient(params):
        mean, precision = unpack(params)
        centered = data - mean
        second = centered.T @ centered / len(data)
        covariance = np.linalg.solve(precision, np.eye(dimensions))
        precision_gradient = (second - covariance) / 2
        symmetric = (precision_gradient + precision_gradient.T) / 2
        return np.r_[precision @ (mean - data.mean(axis=0)), symmetric.ravel()]

    initial = np.r_[np.zeros(dimensions), np.eye(dimensions).ravel()]
    result = gradient_descent(objective, gradient, initial, max_iter=30_000)
    if not result.converged:
        raise ArithmeticError("Gaussian likelihood optimizer did not converge")
    mean, precision = unpack(result.x)
    return mean, np.linalg.solve(precision, np.eye(dimensions))


def numerical_discrete_mle(counts, sample):
    """Optimize categorical logits and a Poisson log-rate on interior examples."""
    frequencies = np.asarray(counts) / np.sum(counts)
    observations = np.asarray(sample)
    target = observations.mean()

    def categorical_loss(logits):
        return logsumexp(logits) - frequencies @ logits

    def categorical_gradient(logits):
        return np.exp(logits - logsumexp(logits)) - frequencies

    def poisson_loss(log_rate):
        rate = np.exp(log_rate[0])
        return rate - target * log_rate[0]

    logits = gradient_descent(categorical_loss, categorical_gradient, np.zeros(len(counts)))
    rate = gradient_descent(poisson_loss, lambda v: np.exp(v) - target, [0.0])
    if not logits.converged or not rate.converged:
        raise ArithmeticError("discrete likelihood optimizer did not converge")
    return np.exp(logits.x - logsumexp(logits.x)), float(np.exp(rate.x[0]))


def regression_example():
    """A quadratic prediction model with Gaussian MLE and zero-mean Gaussian MAP."""
    x = np.linspace(-2, 2, 9)
    y = np.array([1.8, 1.0, 0.7, 0.5, 1.2, 1.3, 2.2, 3.0, 4.6])
    design = np.column_stack((np.ones_like(x), x, x**2))
    maximum_likelihood = ols_normal(design, y)
    penalty = 2.0  # Ratio of known noise variance to prior variance.
    maximum_posterior = ols_normal(
        np.vstack((design, np.sqrt(penalty) * np.eye(design.shape[1]))),
        np.r_[y, np.zeros(design.shape[1])],
    )
    stationarity = design.T @ (design @ maximum_likelihood - y)
    return design, y, penalty, maximum_likelihood, maximum_posterior, stationarity


def main():
    output = Path("outputs/ch6")
    output.mkdir(parents=True, exist_ok=True)
    coverage, biased, unbiased = coverage_experiment()
    print("Coverage on 20,000 samples:", coverage)
    print("Variance averages:", biased, unbiased, "theory:", 4 * 23 / 24, 4)
    fig, ax = plt.subplots(figsize=(12, 5), layout="constrained")
    ax.bar([f"{kind}\n{side}" for kind, side in coverage], list(coverage.values()))
    ax.axhline(0.95, color="red", label="Nominal 95%")
    ax.set(ylim=(0.85, 1), ylabel="Coverage")
    ax.tick_params(axis="x", labelrotation=25)
    ax.legend()
    fig.savefig(output / "coverage.png")
    plt.close(fig)

    print("Frequency table:", sample_summary([5, 15, 25], [3, 4, 3]))
    sample = [1, 3, 3, 5, 6]
    print("Example intervals:", mean_interval(sample), variance_interval(sample),
          proportion_interval(7, 10))
    rng = np.random.default_rng(67)
    data = rng.multivariate_normal([1, -1], [[1.2, 0.2], [0.2, 0.8]], 150)
    print("Univariate MLE:", normal_mle(data[:, 0]), numerical_normal_mle(data[:, 0]))
    print("Multivariate MLE:", vector_summary(data, corrected=False), numerical_normal_mle(data))
    counts, observation = [4, 8, 12], [0, 1, 2, 2, 5]
    print("Categorical and Poisson MLE:", categorical_mle(counts), poisson_mle(observation),
          numerical_discrete_mle(counts, observation))
    for successes, n in ((4, 5), (400, 500)):
        print("Bernoulli MLE/MAP:", successes / n, beta_bernoulli_map(successes, n, 3, 3))

    design, y, _, mle, map_, gradient = regression_example()
    print("OLS line:", ols_line(design[:, 1], y))
    print("Regression MLE/MAP:", mle, map_, "gradient norm:", np.linalg.norm(gradient))
    x = np.linspace(-2, 2, 120)
    fig, ax = plt.subplots()
    ax.scatter(design[:, 1], y, label="Samples")
    for label, coefficients in (("MLE", mle), ("MAP", map_)):
        ax.plot(x, np.polynomial.polynomial.polyval(x, coefficients), label=label)
    ax.set(xlabel="x", ylabel="y")
    ax.legend()
    fig.savefig(output / "regression.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
