"""Exact small LP relaxation for K43, derived from Angeltveit–McKay (2026).

The paper's full LP/gluing proof is not reproduced here. This module transfers
its published R(4,5,n) edge intervals and the excess identity to K43, producing
an integer-checkable interval relaxation.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from math import comb

from .structural import R45_MAX_NEIGHBORHOOD_EDGES, R45_MIN_NEIGHBORHOOD_EDGES

K43_ORDER = 43
K43_DEGREE_MIN = 18
K43_DEGREE_MAX = 24


@dataclass(frozen=True, slots=True)
class VertexExcessInterval:
    degree: int
    dual_neighborhood_order: int
    neighborhood_red_edges_min: int
    neighborhood_red_edges_max: int
    dual_neighborhood_red_edges_min: int
    dual_neighborhood_red_edges_max: int
    doubled_excess_min: int
    doubled_excess_max: int


def k43_vertex_excess_interval(degree: int) -> VertexExcessInterval:
    """Bound one vertex's doubled excess using the published R(4,5,n) table.

    For d=degree, the red neighbourhood has order d and is in R(4,5,d).
    The dual neighbourhood has order 42-d; its blue complement is in
    R(4,5,42-d). Thus red edges in the dual neighbourhood are bounded by
    C(42-d,2)-E_max and C(42-d,2)-e_min respectively.
    """
    if type(degree) is not int or not K43_DEGREE_MIN <= degree <= K43_DEGREE_MAX:
        raise ValueError("K43 degree must be an integer in 18..24")
    dual_order = K43_ORDER - 1 - degree
    if dual_order not in R45_MIN_NEIGHBORHOOD_EDGES:
        raise ValueError("published R(4,5,n) edge interval unavailable for dual order")

    neighborhood_min = R45_MIN_NEIGHBORHOOD_EDGES[degree]
    neighborhood_max = R45_MAX_NEIGHBORHOOD_EDGES[degree]
    dual_min = comb(dual_order, 2) - R45_MAX_NEIGHBORHOOD_EDGES[dual_order]
    dual_max = comb(dual_order, 2) - R45_MIN_NEIGHBORHOOD_EDGES[dual_order]
    degree_term = degree * (K43_ORDER - 2 * degree)

    return VertexExcessInterval(
        degree=degree,
        dual_neighborhood_order=dual_order,
        neighborhood_red_edges_min=neighborhood_min,
        neighborhood_red_edges_max=neighborhood_max,
        dual_neighborhood_red_edges_min=dual_min,
        dual_neighborhood_red_edges_max=dual_max,
        doubled_excess_min=2 * (dual_min - neighborhood_max) - degree_term,
        doubled_excess_max=2 * (dual_max - neighborhood_min) - degree_term,
    )


def check_k43_excess_relaxation(degrees: Sequence[int]) -> dict[str, object]:
    """Check the necessary box-LP relaxation for a proposed K43 degree sequence.

    The LP assigns one real excess variable q_v to each vertex, constrained by
    the exact integer-derived interval for that degree and by sum(q_v)=0.
    Feasibility is equivalent to sum(lower_v)<=0<=sum(upper_v). The relaxation
    intentionally drops correlations between neighbourhoods, so feasibility
    is necessary but not sufficient for a K43 Ramsey colouring.
    """
    if len(degrees) != K43_ORDER:
        raise ValueError("K43 degree sequence must contain exactly 43 entries")
    intervals = [k43_vertex_excess_interval(degree) for degree in degrees]
    degree_sum = sum(degrees)
    lower = sum(item.doubled_excess_min for item in intervals)
    upper = sum(item.doubled_excess_max for item in intervals)
    every_class_straddles_zero = all(
        k43_vertex_excess_interval(degree).doubled_excess_min < 0
        < k43_vertex_excess_interval(degree).doubled_excess_max
        for degree in range(K43_DEGREE_MIN, K43_DEGREE_MAX + 1)
    )
    if degree_sum % 2:
        return {
            "vertices": K43_ORDER,
            "degree_sum": degree_sum,
            "handshake_feasible": False,
            "doubled_excess_lower_bound": lower,
            "doubled_excess_upper_bound": upper,
            "lp_relaxation_feasible": False,
            "relaxation_is_non_pruning_for_admissible_degree_classes": every_class_straddles_zero,
            "reason": "odd degree sum violates the handshaking lemma",
            "scope": "Necessary interval LP relaxation only; not a Ramsey proof.",
        }
    return {
        "vertices": K43_ORDER,
        "degree_sum": degree_sum,
        "red_edges_implied_by_degrees": degree_sum // 2,
        "handshake_feasible": True,
        "doubled_excess_lower_bound": lower,
        "doubled_excess_upper_bound": upper,
        "lp_relaxation_feasible": lower <= 0 <= upper,
        "relaxation_is_non_pruning_for_admissible_degree_classes": every_class_straddles_zero,
        "degree_histogram": {
            str(degree): degrees.count(degree)
            for degree in range(K43_DEGREE_MIN, K43_DEGREE_MAX + 1)
            if degree in degrees
        },
        "vertex_intervals": [asdict(item) for item in intervals],
        "scope": (
            "Exact integer-derived interval LP relaxation transferred from "
            "published R(4,5,n) edge extrema. It ignores correlations between "
            "different neighbourhoods; LP feasibility is necessary, not "
            "sufficient. Every individual degree-class interval currently "
            "straddles zero, so this box relaxation does not prune any "
            "handshake-feasible degree sequence."
        ),
    }
