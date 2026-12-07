import numpy as np
import pytest
from scipy.optimize import minimize

from chapters.ch5_optimization.demo import (
    convexity_examples,
    logistic_problem,
    production_plan,
    publishing_plan,
)
from chapters.ch5_optimization.src.optimization import (
    convexity_by_hessian,
    convexity_by_sampling,
    equality_constrained_quadratic,
    gradient_descent,
    newton,
    project_polyhedron,
    solve_standard_lp,
)


@pytest.mark.parametrize("index, expected", [
    (0, "semidefinite"), (1, "semidefinite"), (2, "positive_definite"),
    (3, "positive_definite"), (4, "nonconvex"), (5, "nonconvex"),
])
def test_convexity(index, expected):
    _, f, h = convexity_examples()[index]
    assert convexity_by_sampling(f, [-2, -2], [2, 2]) == (expected != "nonconvex")
    assert convexity_by_hessian(h, [[0, 0], [1, -1]]) == expected


def test_linear_programs_against_manual_optima():
    np.testing.assert_allclose(publishing_plan(), [800, 0, 0, 600, 200, 200])
    np.testing.assert_allclose(production_plan(), [2, 2, 0, 0])
    with pytest.raises(ValueError):
        solve_standard_lp([1], [[1]], [-1])


@pytest.mark.parametrize("schedule", ["fixed", "decreasing", "backtracking"])
@pytest.mark.parametrize("momentum", [0.0, 0.5])
def test_gradient_descent_against_scipy(schedule, momentum):
    f, g, h = logistic_problem()
    start = [-2, 2]
    oracle = minimize(f, start, jac=g, hess=h, method="trust-exact", options={"gtol": 1e-10})
    result = gradient_descent(f, g, start, schedule, momentum=momentum)
    assert oracle.success and result.converged
    np.testing.assert_allclose(result.x, oracle.x, atol=1e-6)
    assert np.linalg.norm(g(result.x)) <= 1e-7
    if schedule == "backtracking":
        assert np.all(np.diff([f(x) for x in result.path]) <= 1e-12)


def test_newton_solves_scaled_quadratic_in_one_step():
    h = np.diag([2, 100])
    target = np.array([3, -2])

    def f(x):
        return 0.5 * ((x - target) @ h @ (x - target))

    result = newton(f, lambda x: h @ (x - target), lambda x: h, [20, 10])
    assert result.converged and result.iterations == 1
    np.testing.assert_allclose(result.x, target)


def test_armijo_requires_a_finite_initial_objective():
    def objective(x):
        return float(-np.log(x[0]) + x[0]) if x[0] > 0 else np.inf

    with pytest.raises(ValueError, match="finite objective"):
        gradient_descent(objective, lambda x: np.array([1 - 1 / x[0]]), [-1.0])


def test_equality_constraint_and_projection_against_closed_form():
    x, multiplier = equality_constrained_quadratic(np.eye(2), [0, 0], [[1, 2]], [5])
    np.testing.assert_allclose(x, [1, 2])
    np.testing.assert_allclose(multiplier, [-1])
    point = project_polyhedron([2, 2], [[-1, 0], [0, -1], [1, 1]], [0, 0, 1])
    np.testing.assert_allclose(point, [0.5, 0.5], atol=1e-7)
    assert point.sum() <= 1 + 1e-7
