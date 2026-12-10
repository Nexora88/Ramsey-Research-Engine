"""Pair-common-neighbour constraints for exact two-colour K5 analysis."""
from __future__ import annotations

from .graph import Graph


def _triangle_in_mask(rows: tuple[int, ...], mask: int) -> tuple[int, int, int] | None:
    remaining = mask
    while remaining:
        bit = remaining & -remaining
        remaining ^= bit
        u = bit.bit_length() - 1
        u_neighbors = rows[u] & mask & ~(1 << u)
        candidates = u_neighbors
        while candidates:
            other_bit = candidates & -candidates
            candidates ^= other_bit
            v = other_bit.bit_length() - 1
            # Intersect with u_neighbors as well as N(v): all three
            # triangle edges (u,v), (u,w), and (v,w) must be present.
            third = rows[v] & u_neighbors & ~(1 << v)
            if third:
                w = (third & -third).bit_length() - 1
                return (u, v, w)
    return None


def analyze_pair_common_neighborhoods(graph: Graph) -> dict[str, object]:
    """Check every edge's same-colour common neighbourhood for a triangle.

    A red edge uv plus a red triangle in N_R(u) intersect N_R(v) is a red K5.
    The blue statement is identical in the complementary graph. Conversely,
    every monochromatic K5 contains such an edge-plus-common-neighbourhood
    triangle, so this is an independent local characterization of K5-freeness.
    """
    full = (1 << graph.n) - 1
    blue_rows = tuple(
        (~row) & full & ~(1 << vertex)
        for vertex, row in enumerate(graph.adjacency)
    )
    profiles = []
    violations = []
    maximum_common = {"red": 0, "blue": 0}
    for u in range(graph.n):
        for v in range(u + 1, graph.n):
            color = "red" if graph.adjacency[u] & (1 << v) else "blue"
            rows = graph.adjacency if color == "red" else blue_rows
            common = rows[u] & rows[v]
            common_count = common.bit_count()
            maximum_common[color] = max(maximum_common[color], common_count)
            induced_edges = sum(
                (rows[x] & common).bit_count()
                for x in range(graph.n) if common & (1 << x)
            ) // 2
            triangle = _triangle_in_mask(rows, common)
            profiles.append({
                "edge": [u, v],
                "color": color,
                "common_neighbor_count": common_count,
                "same_color_edges_in_common_neighborhood": induced_edges,
                "same_color_triangle": list(triangle) if triangle else None,
            })
            if triangle is not None:
                violations.append({
                    "edge": [u, v],
                    "color": color,
                    "common_neighbors": list(triangle),
                    "monochromatic_k5": [u, v, *triangle],
                })
    return {
        "vertices": graph.n,
        "pairs_checked": len(profiles),
        "maximum_same_color_common_neighbors": maximum_common,
        "all_pair_constraints_satisfied": not violations,
        "violations": violations,
        "profiles": profiles,
        "scope": (
            "For each edge, its same-colour common neighbourhood must be "
            "triangle-free. This condition is equivalent to absence of a "
            "monochromatic K5 when checked over every edge."
        ),
    }
