"""Sample statistics, confidence intervals and parameter estimation."""
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import chi2, norm, t

Vector = NDArray[np.float64]
Side = Literal["two-sided", "lower", "upper"]


@dataclass(frozen=True)
class SampleSummary:
    mean: float
    variance: float
    corrected_variance: float
    relative_frequencies: Vector


def sample_summary(values: ArrayLike, counts: ArrayLike | None = None) -> SampleSummary:
    """Use observations or frequency-table representatives with integer counts."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or not np.all(np.isfinite(x)):
        raise ValueError("expected a finite vector")
    if counts is None:
        x, weights = np.unique(x, return_counts=True)
    else:
        weights = np.asarray(counts, dtype=float)
    if (weights.shape != x.shape or not np.all(np.isfinite(weights))
            or np.any(weights < 0) or np.any(weights != np.floor(weights))):
        raise ValueError("expected one nonnegative integer count per value")
    n = weights.sum()
    if n < 2:
        raise ValueError("corrected variance requires at least two observations")
    mean = float(weights @ x / n)
    squared = weights @ (x - mean) ** 2
    return SampleSummary(mean, squared / n, squared / (n - 1), weights / n)


def vector_summary(sample: ArrayLike, *, corrected: bool = True) -> tuple[Vector, Vector]:
    """Return the component means and covariance matrix."""
    data = np.asarray(sample, dtype=float)
    if data.ndim != 2 or len(data) <= int(corrected) or data.shape[1] == 0:
        raise ValueError("insufficient observations or dimensions")
    mean = np.mean(data, axis=0)
    centered = data - mean
    return mean, centered.T @ centered / (len(data) - int(corrected))


def _tail_probabilities(confidence: float, side: Side) -> tuple[float, float]:
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between zero and one")
    alpha = 1 - confidence
    if side == "two-sided":
        return alpha / 2, alpha / 2
    if side == "lower":
        return alpha, 0
    if side == "upper":
        return 0, alpha
    raise ValueError("unknown interval type")


def mean_interval(sample: ArrayLike, confidence: float = 0.95,
                  side: Side = "two-sided", sigma: float | None = None) -> tuple[float, float]:
    """Normal interval for known standard deviation, Student interval otherwise."""
    lower_tail, upper_tail = _tail_probabilities(confidence, side)
    x = np.asarray(sample, dtype=float)
    if x.ndim != 1 or len(x) < (2 if sigma is None else 1) or not np.all(np.isfinite(x)):
        raise ValueError("insufficient or invalid sample")
    if sigma is not None and (not np.isfinite(sigma) or sigma <= 0):
        raise ValueError("known standard deviation must be positive")
    reference = t(df=len(x) - 1) if sigma is None else norm
    scale = (np.std(x, ddof=1) if sigma is None else sigma) / np.sqrt(len(x))
    mean = float(x.mean())
    lower = mean - reference.isf(lower_tail) * scale if lower_tail else -np.inf
    upper = mean + reference.isf(upper_tail) * scale if upper_tail else np.inf
    return lower, upper


def proportion_interval(successes: int, n: int, confidence: float = 0.95,
                        side: Side = "two-sided") -> tuple[float, float]:
    """Wilson score interval, with the unused endpoint set to 0 or 1."""
    lower_tail, upper_tail = _tail_probabilities(confidence, side)
    if n <= 0 or not 0 <= successes <= n or n % 1 or successes % 1:
        raise ValueError("invalid counts")
    p = successes / n
    z = norm.isf(lower_tail or upper_tail)
    denominator = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denominator
    radius = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
    lower = max(0.0, center - radius) if lower_tail else 0.0
    upper = min(1.0, center + radius) if upper_tail else 1.0
    return lower, upper


def variance_interval(sample: ArrayLike, confidence: float = 0.95,
                      side: Side = "two-sided") -> tuple[float, float]:
    """Chi-squared interval for the variance of a normal population."""
    lower_tail, upper_tail = _tail_probabilities(confidence, side)
    x = np.asarray(sample, dtype=float)
    summary = sample_summary(x)
    df = len(x) - 1
    scaled = df * summary.corrected_variance
    lower = scaled / chi2.isf(lower_tail, df) if lower_tail else 0.0
    upper = scaled / chi2.ppf(upper_tail, df) if upper_tail else np.inf
    return lower, upper


def ols_line(x: ArrayLike, y: ArrayLike) -> tuple[float, float]:
    """Return intercept and slope using the centered closed form."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 1 or y.shape != x.shape or len(x) < 2:
        raise ValueError("expected paired vectors")
    centered = x - x.mean()
    denominator = centered @ centered
    if denominator == 0:
        raise ValueError("predictor has no variation")
    slope = centered @ (y - y.mean()) / denominator
    return float(y.mean() - slope * x.mean()), float(slope)


def _gauss_jordan_inverse(matrix: Vector) -> Vector:
    """Compute a pivoted inverse until the group's Chapter 1 API is available."""
    n = len(matrix)
    augmented = np.column_stack((matrix, np.eye(n)))
    threshold = np.finfo(float).eps * n * np.linalg.norm(matrix, ord=np.inf)
    for column in range(n):
        pivot = column + np.argmax(np.abs(augmented[column:, column]))
        if abs(augmented[pivot, column]) <= threshold:
            raise ValueError("design is rank deficient or ill-conditioned")
        augmented[[column, pivot]] = augmented[[pivot, column]]
        augmented[column] /= augmented[column, column]
        for row in range(n):
            if row != column:
                augmented[row] -= augmented[row, column] * augmented[column]
    return augmented[:, n:]


def ols_normal(design: ArrayLike, y: ArrayLike) -> Vector:
    """Solve the normal equations for a design matrix that includes any intercept."""
    x, y = np.asarray(design, dtype=float), np.asarray(y, dtype=float)
    if x.ndim != 2 or not x.size or y.shape != (len(x),):
        raise ValueError("incompatible design and response")
    return _gauss_jordan_inverse(x.T @ x) @ (x.T @ y)


def normal_mle(sample: ArrayLike) -> tuple[float, float]:
    """Estimate the mean and population variance of a normal model."""
    x = np.asarray(sample, dtype=float)
    if x.ndim != 1 or not x.size or not np.all(np.isfinite(x)):
        raise ValueError("expected a finite sample vector")
    return float(x.mean()), float(x.var())


def categorical_mle(counts: ArrayLike) -> Vector:
    """Estimate category probabilities, retaining categories with zero counts."""
    x = np.asarray(counts, dtype=float)
    if (x.ndim != 1 or not np.all(np.isfinite(x)) or np.any(x < 0)
            or np.any(x != np.floor(x)) or x.sum() <= 0):
        raise ValueError("expected nonnegative integer counts with a positive sum")
    return x / x.sum()


def poisson_mle(sample: ArrayLike) -> float:
    """Return the sample mean for nonnegative integer Poisson observations."""
    x = np.asarray(sample, dtype=float)
    if (x.ndim != 1 or not x.size or not np.all(np.isfinite(x))
            or np.any(x < 0) or np.any(x != np.floor(x))):
        raise ValueError("expected a sample of nonnegative integers")
    return float(x.mean())


def beta_bernoulli_map(successes: int, n: int, alpha: float, beta: float) -> tuple[float, ...]:
    """Return the posterior modes. An empty tuple denotes a flat posterior."""
    if n < 0 or not 0 <= successes <= n or n % 1 or successes % 1:
        raise ValueError("invalid Bernoulli counts")
    if not (np.isfinite(alpha) and np.isfinite(beta) and alpha > 0 and beta > 0):
        raise ValueError("Beta parameters must be positive and finite")
    a, b = successes + alpha, n - successes + beta
    if a > 1 and b > 1:
        return ((a - 1) / (a + b - 2),)
    if a < 1 and b < 1:
        return (0.0, 1.0)
    if a == b == 1:
        return ()
    return (0.0,) if a < 1 or (a == 1 and b > 1) else (1.0,)
