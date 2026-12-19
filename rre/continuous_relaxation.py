"""Continuous LP relaxation of the exact K5-free two-colouring constraints.

For each 5-set S, integral edge variables x_e in {0,1} obey
1 <= sum_{e in E(S)} x_e <= 9. These are exactly the two K5 clauses
when variables are integral. The LP relaxes x_e to [0,1]; fractional
feasibility is not a graph witness and never proves Ramsey feasibility.
"""
from __future__ import annotations

from itertools import combinations
from typing import Any


def solve_k5_relaxation(
    n: int,
    *,
    degree_lower: int | None = None,
    degree_upper: int | None = None,
) -> dict[str, Any]:
    if type(n) is not int or n < 5:
        raise ValueError("n must be an integer >= 5")
    if (degree_lower is None) != (degree_upper is None):
        raise ValueError("degree bounds must be supplied together")
    if degree_lower is not None and (
        type(degree_lower) is not int or type(degree_upper) is not int
        or not 0 <= degree_lower <= degree_upper <= n - 1
    ):
        raise ValueError("invalid degree bounds")
    try:
        from scipy.optimize import linprog
    except ImportError as exc:
        raise RuntimeError("install the optional optimization extra: scipy") from exc

    edges = list(combinations(range(n), 2))
    edge_index = {edge: i for i, edge in enumerate(edges)}
    rows: list[list[float]] = []
    rhs: list[float] = []
    for five in combinations(range(n), 5):
        indices = [edge_index[edge] for edge in combinations(five, 2)]
        upper = [0.0] * len(edges)
        lower = [0.0] * len(edges)
        for i in indices:
            upper[i] = 1.0
            lower[i] = -1.0
        rows.extend((upper, lower))
        rhs.extend((9.0, -1.0))
    if degree_lower is not None:
        for vertex in range(n):
            upper = [0.0] * len(edges)
            lower = [0.0] * len(edges)
            for edge, i in edge_index.items():
                if vertex in edge:
                    upper[i] = 1.0
                    lower[i] = -1.0
            rows.extend((upper, lower))
            rhs.extend((float(degree_upper), -float(degree_lower)))

    result = linprog(
        c=[0.0] * len(edges),
        A_ub=rows,
        b_ub=rhs,
        bounds=[(0.0, 1.0)] * len(edges),
        method="highs",
    )
    if not result.success:
        return {
            "schema": "rre.k5-continuous-relaxation",
            "schema_version": 1,
            "vertices": n,
            "status": "INFEASIBLE" if result.status == 2 else "UNKNOWN",
            "solver_message": result.message,
            "is_integral_witness": False,
        }
    values = [float(x) for x in result.x]
    max_violation = max((
        max(
            0.0,
            1.0 - sum(values[edge_index[e]] for e in combinations(five, 2)),
            sum(values[edge_index[e]] for e in combinations(five, 2)) - 9.0,
        )
        for five in combinations(range(n), 5)
    ), default=0.0))
    return {
        "schema": "rre.k5-continuous-relaxation",
        "schema_version": 1,
        "vertices": n,
        "edge_variables": len(edges),
        "five_set_constraints": 2 * (n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120),
        "degree_bounds": None if degree_lower is None else [degree_lower, degree_upper],
        "status": "LP_FEASIBLE",
        "solver": "scipy.optimize.linprog(method=highs)",
        "max_constraint_violation": max_violation,
        "edge_values": [[u, v, values[i]] for i, (u, v) in enumerate(edges)],
        "is_integral_witness": all(abs(x - round(x)) <= 1e-9 for x in values),
        "warning": "fractional feasibility is not a two-colouring witness and is not a Ramsey proof",
    }
