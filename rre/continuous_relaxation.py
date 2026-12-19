"""Sparse continuous LP relaxation for two-colour K5-free graphs.

For every five-set S, binary red-edge variables obey 1 <= sum(x_e) <= 9.
Relaxing x_e to [0,1] gives a necessary-condition LP, not a graph witness.
A reference colouring objective finds a fractional point near a supplied seed.
"""
from __future__ import annotations

from collections.abc import Iterable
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
    reference_red_edges: Iterable[tuple[int, int]] | None = None,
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
        import numpy as np
        from scipy.optimize import linprog
        from scipy.sparse import coo_matrix
    except ImportError as exc:
        raise RuntimeError("install the optimization extra: scipy and numpy") from exc

    edges = list(combinations(range(n), 2))
    edge_index = {edge: i for i, edge in enumerate(edges)}
    reference: set[tuple[int, int]] | None = None
    if reference_red_edges is not None:
        reference = set()
        for edge in reference_red_edges:
            if len(edge) != 2:
                raise ValueError("reference edges must be endpoint pairs")
            u, v = sorted(edge)
            if u == v or not (0 <= u < n and 0 <= v < n):
                raise ValueError("reference edge outside graph")
            reference.add((u, v))
    objective = (
        np.zeros(len(edges), dtype=np.float64)
        if reference is None
        else np.asarray([-1.0 if edge in reference else 1.0 for edge in edges])
    )

    five_sets = n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120
    base_rows = 2 * five_sets
    degree_rows = 0 if degree_lower is None else 2 * n
    total_rows = base_rows + degree_rows
    nnz = 20 * five_sets + (0 if degree_lower is None else 2 * n * (n - 1))
    row_indices = np.empty(nnz, dtype=np.int32)
    col_indices = np.empty(nnz, dtype=np.int32)
    values = np.empty(nnz, dtype=np.float64)
    rhs = np.empty(total_rows, dtype=np.float64)

    pos = 0
    for index, five in enumerate(combinations(range(n), 5)):
        cols = np.fromiter(
            (edge_index[edge] for edge in combinations(five, 2)),
            dtype=np.int32,
            count=10,
        )
        row_indices[pos:pos + 10] = 2 * index
        col_indices[pos:pos + 10] = cols
        values[pos:pos + 10] = 1.0
        row_indices[pos + 10:pos + 20] = 2 * index + 1
        col_indices[pos + 10:pos + 20] = cols
        values[pos + 10:pos + 20] = -1.0
        rhs[2 * index:2 * index + 2] = (9.0, -1.0)
        pos += 20

    if degree_lower is not None:
        row = base_rows
        for vertex in range(n):
            incident = [i for edge, i in edge_index.items() if vertex in edge]
            count = len(incident)
            row_indices[pos:pos + count] = row
            col_indices[pos:pos + count] = incident
            values[pos:pos + count] = 1.0
            pos += count
            row_indices[pos:pos + count] = row + 1
            col_indices[pos:pos + count] = incident
            values[pos:pos + count] = -1.0
            pos += count
            rhs[row:row + 2] = (float(degree_upper), -float(degree_lower))
            row += 2

    matrix = coo_matrix(
        (values[:pos], (row_indices[:pos], col_indices[:pos])),
        shape=(total_rows, len(edges)),
    ).tocsr()
    result = linprog(
        c=objective,
        A_ub=matrix,
        b_ub=rhs,
        bounds=[(0.0, 1.0)] * len(edges),
        method="highs",
    )
    if not result.success:
        return {
            "schema": "rre.k5-continuous-relaxation",
            "schema_version": 2,
            "vertices": n,
            "status": "INFEASIBLE" if result.status == 2 else "UNKNOWN",
            "solver_message": result.message,
            "is_integral_witness": False,
        }

    values_out = [float(x) for x in result.x]
    max_violation = max((
        max(
            0.0,
            1.0 - sum(values_out[edge_index[e]] for e in combinations(five, 2)),
            sum(values_out[edge_index[e]] for e in combinations(five, 2)) - 9.0,
        )
        for five in combinations(range(n), 5)
    ), default=0.0)
    reference_graph = None if reference is None else Graph.from_edges(n, reference)
    return {
        "schema": "rre.k5-continuous-relaxation",
        "schema_version": 2,
        "vertices": n,
        "edge_variables": len(edges),
        "five_set_constraints": base_rows,
        "degree_bounds": None if degree_lower is None else [degree_lower, degree_upper],
        "reference_graph_sha256": None if reference_graph is None else reference_graph.digest(),
        "objective": "feasibility" if reference is None else "minimise Hamming distance to reference colouring",
        "status": "LP_FEASIBLE",
        "solver": "scipy.optimize.linprog(method=highs) sparse CSR",
        "max_constraint_violation": max_violation,
        "edge_values": [[u, v, values_out[i]] for i, (u, v) in enumerate(edges)],
        "is_integral_witness": all(abs(x - round(x)) <= 1e-9 for x in values_out),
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
