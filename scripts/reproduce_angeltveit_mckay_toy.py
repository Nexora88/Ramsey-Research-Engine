"""Small exact-rational reproduction of two local ideas in Angeltveit–McKay (2026).

This is a teaching fixture, not a reproduction of the paper's full LP,
R(4,5,n) catalogues, or production-scale gluing computation.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from typing import Any

# (minimum e(F_v^-), maximum e(F_v^+), degree-dependent constant)
LOCAL_BOUNDS = {
    24: (104, 127, 24),
    23: (119, 118, 0),
    22: (135, 112, -22),
    21: (149, 106, -42),
}


def exact_local_excess_minima() -> dict[int, dict[str, int]]:
    """Solve exact LP slices: min x-y+c, x>=L, y<=U."""
    result: dict[int, dict[str, int]] = {}
    for degree, (lower_x, upper_y, constant) in LOCAL_BOUNDS.items():
        optimum = Fraction(lower_x - upper_y + constant, 1)
        result[degree] = {
            "lower_neighbourhood_edges": lower_x,
            "upper_dual_neighbourhood_edges": upper_y,
            "constant": constant,
            "minimum_contribution": int(optimum),
        }
    return result


VERTICES = ("a", "b", "k", "x1", "x2", "y1", "y2", "l")
INDEX = {name: i for i, name in enumerate(VERTICES)}
UNKNOWN_CROSS_EDGES = tuple(
    sorted(tuple(sorted((INDEX[x], INDEX[y])))
           for x in ("x1", "x2") for y in ("y1", "y2"))
)
FIXED_RED_EDGES = {
    tuple(sorted((INDEX[u], INDEX[v])))
    for u, v in (
        ("a", "b"), ("a", "k"), ("b", "k"),
        ("a", "y1"), ("a", "y2"),
        ("b", "x1"), ("b", "x2"),
        ("k", "x1"), ("k", "x2"),
        ("k", "y1"), ("k", "y2"),
        ("x1", "x2"), ("y1", "y2"),
    )
}


def monochromatic_k5s(n: int, red_edges: set[tuple[int, int]]) -> dict[str, list[list[str]]]:
    all_edges = {tuple(sorted(edge)) for edge in combinations(range(n), 2)}
    red = {tuple(sorted(edge)) for edge in red_edges}
    blue = all_edges - red
    found: dict[str, list[list[str]]] = {"red": [], "blue": []}
    for colour, name in ((red, "red"), (blue, "blue")):
        for vertices in combinations(range(n), 5):
            required = {tuple(sorted(edge)) for edge in combinations(vertices, 2)}
            if required <= colour:
                found[name].append([VERTICES[v] for v in vertices])
    return found


def toy_gluing_enumeration() -> dict[str, Any]:
    """Enumerate all 2^4 cross-edge completions of two pointed toy graphs."""
    records = []
    for mask in range(1 << len(UNKNOWN_CROSS_EDGES)):
        red = set(FIXED_RED_EDGES)
        red.update(
            edge for bit, edge in enumerate(UNKNOWN_CROSS_EDGES)
            if mask & (1 << bit)
        )
        cliques = monochromatic_k5s(len(VERTICES), red)
        records.append({
            "mask": mask,
            "red_cross_edges": [
                [VERTICES[u], VERTICES[v]]
                for bit, (u, v) in enumerate(UNKNOWN_CROSS_EDGES)
                if mask & (1 << bit)
            ],
            "red_k5s": cliques["red"],
            "blue_k5s": cliques["blue"],
            "valid": not cliques["red"] and not cliques["blue"],
        })
    return {
        "vertices": list(VERTICES),
        "shared_overlap": ["k"],
        "pointed_roots": ["a", "b"],
        "unknown_cross_edges": [
            [VERTICES[u], VERTICES[v]] for u, v in UNKNOWN_CROSS_EDGES
        ],
        "completion_count": len(records),
        "valid_completions": sum(record["valid"] for record in records),
        "invalid_completions": sum(not record["valid"] for record in records),
        "records": records,
    }


def main() -> None:
    import json
    print(json.dumps({
        "exact_local_excess": exact_local_excess_minima(),
        "toy_gluing": toy_gluing_enumeration(),
    }, indent=2))


if __name__ == "__main__":
    main()
