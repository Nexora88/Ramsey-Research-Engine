"""Continuous LP relaxation of the exact K5-free two-colouring constraints.

For each 5-set S, integral edge variables x_e in {0,1} obey
1 <= sum_{e in E(S)} x_e <= 9. These are exactly the two K5 clauses
when variables are integral. The LP relaxes x_e to [0,1]; fractional
feasibility is not a graph witness and never proves Ramsey feasibility.
"""
from __future__ import annotations

from itertools import combinations
from typing import Any

from rre.edge_perturbation import monochromatic_k5s
from rre.graph import Graph
from rre.verify import verify_graph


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



def round_lp_solution(
    relaxation: dict[str, Any],
    *,
    thresholds: tuple[float, ...] = (0.45, 0.50, 0.55),
) -> dict[str, Any]:
    """Deterministically round an LP point and independently score each graph."""
    if relaxation.get("status") != "LP_FEASIBLE":
        raise ValueError("rounding requires an LP_FEASIBLE result")
    n = relaxation.get("vertices")
    if type(n) is not int or n < 5:
        raise ValueError("relaxation result has an invalid vertex count")
    values = {
        (int(u), int(v)): float(value)
        for u, v, value in relaxation.get("edge_values", [])
    }
    expected = n * (n - 1) // 2
    if len(values) != expected:
        raise ValueError("relaxation result does not contain every edge variable")
    if not thresholds or any(not 0.0 < t < 1.0 for t in thresholds):
        raise ValueError("thresholds must be nonempty values strictly between 0 and 1")
    candidates = []
    for threshold in thresholds:
        graph = Graph.from_edges(
            n, (edge for edge, value in values.items() if value >= threshold)
        )
        violations = monochromatic_k5s(graph)
        verification = verify_graph(graph)
        candidates.append({
            "threshold": threshold,
            "graph_sha256": graph.digest(),
            "red_edges": graph.edges(),
            "monochromatic_k5_count": len(violations),
            "verification": verification,
            "witness_verified": verification["valid"],
        })
    best = min(candidates, key=lambda item: (
        item["monochromatic_k5_count"], abs(item["threshold"] - 0.5)
    ))
    return {
        "schema": "rre.k5-continuous-relaxation-rounding",
        "schema_version": 1,
        "vertices": n,
        "thresholds": list(thresholds),
        "candidates": candidates,
        "best_candidate_sha256": best["graph_sha256"],
        "verified_witness_found": any(item["witness_verified"] for item in candidates),
        "interpretation": (
            "Rounding is heuristic. Only witness_verified=true is a valid graph "
            "certificate; failure to find one is inconclusive."
        ),
    }
