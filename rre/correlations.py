"""Exact pair/neighbourhood correlation identities for two-colour graphs.

The routines expose the pair variables that a stronger K43 relaxation must
couple. They are exact audits of a supplied graph, not a solver or a proof
that an unobserved graph exists.
"""
from __future__ import annotations

from math import comb
from typing import Any

from .graph import Graph


def analyze_neighborhood_correlations(graph: Graph) -> dict[str, Any]:
    """Audit pair-common-neighbour variables and their double-counting equations.

    For every unordered pair (u,v), record common red and blue neighbours.
    Exact identities:
      sum_{u<v} |N_R(u) intersect N_R(v)| = sum_w C(d_R(w),2)
      sum_{u<v} |N_B(u) intersect N_B(v)| = sum_w C(d_B(w),2)
    Restricting the pair sum to red (blue) edges gives three times the
    corresponding monochromatic-triangle count, equivalently
    sum_w e_R(N_R(w)) (sum_w e_B(N_B(w))).
    """
    n = graph.n
    full = (1 << n) - 1
    red_degrees = [row.bit_count() for row in graph.adjacency]
    blue_rows = tuple(
        (~row) & full & ~(1 << v) for v, row in enumerate(graph.adjacency)
    )
    blue_degrees = [row.bit_count() for row in blue_rows]

    red_common_sum = 0
    blue_common_sum = 0
    red_edge_common_sum = 0
    blue_edge_common_sum = 0
    red_pair_count = 0
    blue_pair_count = 0
    max_red_common = 0
    max_blue_common = 0
    pair_rows: list[dict[str, int | str]] = []

    for u in range(n):
        for v in range(u + 1, n):
            red_common = (graph.adjacency[u] & graph.adjacency[v]).bit_count()
            blue_common = (blue_rows[u] & blue_rows[v]).bit_count()
            is_red = bool(graph.adjacency[u] & (1 << v))
            red_common_sum += red_common
            blue_common_sum += blue_common
            max_red_common = max(max_red_common, red_common)
            max_blue_common = max(max_blue_common, blue_common)
            if is_red:
                red_pair_count += 1
                red_edge_common_sum += red_common
            else:
                blue_pair_count += 1
                blue_edge_common_sum += blue_common
            pair_rows.append({
                "u": u, "v": v, "pair_color": "red" if is_red else "blue",
                "red_common_neighbors": red_common,
                "blue_common_neighbors": blue_common,
            })

    red_wedges = sum(comb(degree, 2) for degree in red_degrees)
    blue_wedges = sum(comb(degree, 2) for degree in blue_degrees)
    red_neighborhood_edges = 0
    blue_neighborhood_edges = 0
    for v in range(n):
        red_mask = graph.adjacency[v]
        blue_mask = blue_rows[v]
        red_neighborhood_edges += sum(
            (graph.adjacency[u] & red_mask).bit_count()
            for u in range(n) if red_mask & (1 << u)
        ) // 2
        blue_neighborhood_edges += sum(
            (blue_rows[u] & blue_mask).bit_count()
            for u in range(n) if blue_mask & (1 << u)
        ) // 2

    equations = {
        "red_pair_common_sum_equals_red_wedges": red_common_sum == red_wedges,
        "blue_pair_common_sum_equals_blue_wedges": blue_common_sum == blue_wedges,
        "red_edge_common_sum_equals_red_neighborhood_edges":
            red_edge_common_sum == red_neighborhood_edges,
        "blue_edge_common_sum_equals_blue_neighborhood_edges":
            blue_edge_common_sum == blue_neighborhood_edges,
        "red_plus_blue_pair_count_equals_total_pairs":
            red_pair_count + blue_pair_count == comb(n, 2),
    }
    return {
        "vertices": n,
        "pairs": comb(n, 2),
        "red_edges": red_pair_count,
        "blue_edges": blue_pair_count,
        "maximum_red_common_neighbors_over_all_pairs": max_red_common,
        "maximum_blue_common_neighbors_over_all_pairs": max_blue_common,
        "red_common_neighbor_pair_sum": red_common_sum,
        "red_wedge_count_from_degrees": red_wedges,
        "blue_common_neighbor_pair_sum": blue_common_sum,
        "blue_wedge_count_from_degrees": blue_wedges,
        "red_edge_common_neighbor_sum": red_edge_common_sum,
        "red_neighborhood_induced_edge_sum": red_neighborhood_edges,
        "blue_edge_common_neighbor_sum": blue_edge_common_sum,
        "blue_neighborhood_induced_edge_sum": blue_neighborhood_edges,
        "equations": equations,
        "all_correlation_identities_hold": all(equations.values()),
        "pair_variables": pair_rows,
        "scope": (
            "Exact pair/neighbourhood double-counting identities for this "
            "labelled graph. These identities expose correlations omitted by "
            "the box-LP; they are not by themselves a K43 exclusion or witness."
        ),
    }
