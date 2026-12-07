"""Run from the repository root with python -m chapters.ch5_optimization.demo."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from .src.optimization import (
    convexity_by_hessian,
    convexity_by_sampling,
    equality_constrained_quadratic,
    gradient_descent,
    newton,
    project_polyhedron,
    solve_standard_lp,
)


def convexity_examples():
    """Six two-dimensional functions and their analytical Hessians."""
    return [
        ("affine", lambda x: x.sum(), lambda x: np.zeros((2, 2))),
        ("square_one_axis", lambda x: x[0] ** 2, lambda x: np.diag([2, 0])),
        ("quadratic", lambda x: x @ x, lambda x: 2 * np.eye(2)),
        ("exponential", lambda x: np.exp(x).sum(), lambda x: np.diag(np.exp(x))),
        ("saddle", lambda x: x[0] ** 2 - x[1] ** 2, lambda x: np.diag([2, -2])),
        ("negative_quartic", lambda x: -(x**4).sum(), lambda x: np.diag(-12 * x**2)),
    ]


def publishing_plan():
    # C→A, C→B, D→A, D→B, unused C stock, unused D stock.
    return solve_standard_lp(
        [50, 80, 100, 40, 0, 0],
        [[1, 0, 1, 0, 0, 0], [0, 1, 0, 1, 0, 0],
         [1, 1, 0, 0, 1, 0], [0, 0, 1, 1, 0, 1]],
        [800, 600, 1000, 800],
    )


def production_plan():
    # Maximize profit 3x+2y under x+y <= 4 and x <= 2, using two slacks.
    return solve_standard_lp([-3, -2, 0, 0], [[1, 1, 1, 0], [1, 0, 0, 1]], [4, 2])


def logistic_problem():
    data = np.array([[-2, 0], [-1, -1], [0, -1], [0, 1], [1, 1], [2, 0]], dtype=float)
    y = np.array([0, 0, 1, 0, 1, 1])
    regularization = 0.2

    def objective(w):
        logits = data @ w
        return np.mean(np.logaddexp(0, logits) - y * logits) + regularization * (w @ w) / 2

    def gradient(w):
        return data.T @ (expit(data @ w) - y) / len(y) + regularization * w

    def hessian(w):
        p = expit(data @ w)
        return data.T @ ((p * (1 - p))[:, None] * data) / len(y) + regularization * np.eye(2)

    return objective, gradient, hessian


def main():
    output = Path("outputs/ch5")
    output.mkdir(parents=True, exist_ok=True)
    for name, f, hessian in convexity_examples():
        print(name, convexity_by_sampling(f, [-2, -2], [2, 2]),
              convexity_by_hessian(hessian, [[-1, 1], [0, 0], [1, -1]]))

    transport = publishing_plan()
    print("Transport:", transport, "cost (thousand VND):", transport @ [50, 80, 100, 40, 0, 0])
    print("Production:", production_plan())
    region = np.array([[0, 0], [2, 0], [2, 2], [0, 4], [0, 0]])
    fig, ax = plt.subplots()
    ax.fill(*region.T, alpha=0.3, label="Feasible region")
    ax.scatter(2, 2, label="Optimum", color="red")
    ax.set(xlabel="x", ylabel="y")
    ax.legend()
    fig.savefig(output / "production.png")
    plt.close(fig)

    f, g, h = logistic_problem()
    initial = np.array([-2.0, 2.0])
    results = {
        f"{schedule}, momentum={momentum}": gradient_descent(
            f, g, initial, schedule, step=1.0, momentum=momentum
        )
        for schedule in ("fixed", "decreasing", "backtracking")
        for momentum in (0.0, 0.5)
    }
    results["Newton"] = newton(f, g, h, initial)
    oracle = minimize(f, initial, jac=g, hess=h, method="trust-exact",
                      options={"gtol": 1e-10})
    print("Logistic oracle:", oracle.x)
    print("Large fixed step converged:",
          gradient_descent(f, g, initial, "fixed", step=20, max_iter=100).converged)
    axis = np.linspace(-2.3, 2.3, 80)
    grid_x, grid_y = np.meshgrid(axis, axis)
    levels = np.array([f(np.array([x, y])) for x, y in zip(grid_x.ravel(), grid_y.ravel())])
    fig, (contours, loss) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    contours.contour(grid_x, grid_y, levels.reshape(grid_x.shape), levels=14)
    for label, result in results.items():
        print(label, result.iterations, result.converged, np.linalg.norm(g(result.x)))
        contours.plot(*result.path.T, marker=".", markersize=2)
        loss.plot([f(point) for point in result.path], label=label)
    contours.set(xlabel="w1", ylabel="w2", title="Parameter trajectories")
    loss.set(xlabel="Iteration", ylabel="Loss", title="Logistic convergence", xscale="symlog")
    loss.legend(fontsize=8)
    fig.savefig(output / "logistic.png")
    plt.close(fig)

    x, multiplier = equality_constrained_quadratic(np.eye(2), [0, 0], [[1, 2]], [5])
    print("Lagrange:", x, multiplier, "closed form [1, 2], -1")
    p = project_polyhedron([2, 2], [[-1, 0], [0, -1], [1, 1]], [0, 0, 1])
    print("Projection:", p, "geometric answer [0.5, 0.5]")


if __name__ == "__main__":
    main()
