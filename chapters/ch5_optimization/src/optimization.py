"""Numerical convexity checks and optimization algorithms."""
from dataclasses import dataclass
from typing import Callable, Literal

import numpy as np
from cvxopt import matrix, solvers
from numpy.typing import ArrayLike, NDArray
from scipy.optimize import linprog

Vector = NDArray[np.float64]
Objective = Callable[[Vector], float]
Derivative = Callable[[Vector], Vector]


def convexity_by_sampling(f: Objective, lower: ArrayLike, upper: ArrayLike,
                          samples: int = 1000, seed: int = 5) -> bool:
    """Look for a violation of Jensen's inequality on a box."""
    rng = np.random.default_rng(seed)
    left = rng.uniform(lower, upper, size=(samples, np.size(lower)))
    right = rng.uniform(lower, upper, size=left.shape)
    for x, y, t in zip(left, right, rng.random(samples)):
        if f(t * x + (1 - t) * y) > t * f(x) + (1 - t) * f(y) + 1e-10:
            return False
    return True


def convexity_by_hessian(hessian: Derivative, points: ArrayLike,
                         tolerance: float = 1e-9) -> str:
    """Classify the Hessians at supplied points via their minimum eigenvalues."""
    minima = [np.linalg.eigvalsh(hessian(x))[0] for x in np.atleast_2d(points)]
    if min(minima) < -tolerance:
        return "nonconvex"
    if min(minima) > tolerance:
        return "positive_definite"
    return "semidefinite"


def solve_standard_lp(cost: ArrayLike, coefficients: ArrayLike,
                      totals: ArrayLike) -> Vector:
    """Minimize c @ x with A @ x = b and x >= 0."""
    result = linprog(cost, A_eq=coefficients, b_eq=totals, bounds=(0, None))
    if not result.success:
        raise ValueError(result.message)
    if np.any(result.x < -1e-8) or not np.allclose(
        np.asarray(coefficients) @ result.x, totals, rtol=0, atol=1e-7
    ):
        raise ArithmeticError("LP solver returned an infeasible point")
    return result.x


@dataclass(frozen=True)
class OptimizationResult:
    """Iterates include the initial point and the final accepted point."""

    path: Vector
    converged: bool

    @property
    def x(self) -> Vector:
        return self.path[-1]

    @property
    def iterations(self) -> int:
        return len(self.path) - 1


def _armijo(f: Objective, x: Vector, g: Vector, direction: Vector,
            initial_step: float) -> float:
    value = f(x)
    if not np.isfinite(value):
        raise ValueError("line search requires a finite objective at the current point")
    slope = g @ direction
    step = initial_step
    for _ in range(60):
        if f(x + step * direction) <= value + 1e-4 * step * slope:
            return step
        step *= 0.5
    raise ArithmeticError("Armijo line search failed")


def gradient_descent(f: Objective, gradient: Derivative, initial: ArrayLike,
                     schedule: Literal["fixed", "decreasing", "backtracking"] = "backtracking",
                     step: float = 1.0, momentum: float = 0.0,
                     tolerance: float = 1e-7, max_iter: int = 10_000) -> OptimizationResult:
    """Use a fixed, inverse-square-root, or Armijo step with optional momentum."""
    if schedule not in {"fixed", "decreasing", "backtracking"}:
        raise ValueError("unknown step schedule")
    if step <= 0 or not 0 <= momentum < 1 or tolerance <= 0 or max_iter < 0:
        raise ValueError("invalid optimizer parameters")
    x = np.array(initial, dtype=float)
    path = [x]
    direction = np.zeros_like(x)
    for iteration in range(max_iter):
        g = gradient(x)
        if np.linalg.norm(g) <= tolerance:
            return OptimizationResult(np.array(path), True)
        direction = momentum * direction - g
        rate = step
        if schedule == "decreasing":
            rate /= np.sqrt(iteration + 1)
        elif schedule == "backtracking":
            if g @ direction >= 0:
                direction = -g
            rate = _armijo(f, x, g, direction, rate)
        x = x + rate * direction
        if not np.all(np.isfinite(x)):
            raise ArithmeticError("nonfinite gradient-descent iterate")
        path.append(x)
    return OptimizationResult(np.array(path), np.linalg.norm(gradient(x)) <= tolerance)


def newton(f: Objective, gradient: Derivative, hessian: Derivative,
           initial: ArrayLike, tolerance: float = 1e-7,
           max_iter: int = 100) -> OptimizationResult:
    """Use a damped Newton step, with a gradient step for a singular or uphill direction."""
    x = np.array(initial, dtype=float)
    path = [x]
    for _ in range(max_iter):
        g = gradient(x)
        if np.linalg.norm(g) <= tolerance:
            return OptimizationResult(np.array(path), True)
        try:
            direction = np.linalg.solve(hessian(x), -g)
        except np.linalg.LinAlgError:
            direction = -g
        if g @ direction >= 0:
            direction = -g
        x = x + _armijo(f, x, g, direction, 1.0) * direction
        path.append(x)
    return OptimizationResult(np.array(path), np.linalg.norm(gradient(x)) <= tolerance)


def equality_constrained_quadratic(hessian: ArrayLike, linear: ArrayLike,
                                   constraints: ArrayLike, targets: ArrayLike) -> tuple[Vector, Vector]:
    """Solve the Lagrange system of a positive-definite quadratic with C @ x = d."""
    h = np.asarray(hessian, dtype=float)
    c = np.asarray(constraints, dtype=float)
    kkt = np.block([[h, c.T], [c, np.zeros((len(c), len(c)))]])
    solution = np.linalg.solve(kkt, np.concatenate((-np.asarray(linear), targets)))
    return solution[:len(h)], solution[len(h):]


def project_polyhedron(point: ArrayLike, inequalities: ArrayLike, limits: ArrayLike) -> Vector:
    """Project a point onto G @ x <= h using CVXOPT."""
    p = np.asarray(point, dtype=float)
    g = np.asarray(inequalities, dtype=float)
    h = np.asarray(limits, dtype=float)
    result = solvers.qp(matrix(np.eye(len(p))), matrix(-p), matrix(g), matrix(h),
                        options={"show_progress": False, "abstol": 1e-9, "reltol": 1e-9})
    if result["status"] != "optimal":
        raise ValueError(f"QP status: {result['status']}")
    projected = np.asarray(result["x"]).ravel()
    if np.any(g @ projected - h > 1e-7):
        raise ArithmeticError("QP solver returned an infeasible point")
    return projected
