"""Independent bitset-based exhaustive audit of Ge et al. Example 6.1/6.2.

This intentionally uses adjacency-bitset clique tests rather than the Boolean
edge-colour matrix implementation in audit_ge_2022_example_6_2.py.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
from typing import Iterable

ORDER = 43
RED_LENGTHS = frozenset({1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21})
CHANGED_EDGES = frozenset(
    tuple(sorted((i, (i + 1) % ORDER)))
    for i in (4, 5, 6, 7, 13, 14, 15, 16, 23, 24, 30, 33, 39, 40, 41)
) | {(11, 32)}


def build_colour_bitsets(
    extra_blue_edges: Iterable[tuple[int, int]] = (),
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Build red/blue adjacency rows as integer bitsets."""
    flips = set(CHANGED_EDGES)
    for u, v in extra_blue_edges:
        if type(u) is not int or type(v) is not int or not (
            0 <= u < ORDER and 0 <= v < ORDER and u != v
        ):
            raise ValueError(f"invalid edge: {(u, v)}")
        flips.add(tuple(sorted((u, v))))

    red = [0] * ORDER
    blue = [0] * ORDER
    for u in range(ORDER):
        for v in range(u + 1, ORDER):
            distance = min((v - u) % ORDER, (u - v) % ORDER)
            is_red = (distance in RED_LENGTHS) ^ ((u, v) in flips)
            target = red if is_red else blue
            target[u] |= 1 << v
            target[v] |= 1 << u
    return tuple(red), tuple(blue)


def is_clique(rows: tuple[int, ...], vertices: tuple[int, ...]) -> bool:
    """Check a vertex set by bitset containment, independently per vertex."""
    vertex_mask = sum(1 << vertex for vertex in vertices)
    for vertex in vertices:
        required = vertex_mask ^ (1 << vertex)
        if rows[vertex] & required != required:
            return False
    return True


def enumerate_k5s(
    extra_blue_edges: Iterable[tuple[int, int]] = (),
) -> dict[str, object]:
    """Enumerate all monochromatic 5-cliques using bitset adjacency."""
    red, blue = build_colour_bitsets(extra_blue_edges)
    found: dict[str, list[list[int]]] = {"red": [], "blue": []}
    total = 0
    for vertices in itertools.combinations(range(ORDER), 5):
        total += 1
        if is_clique(red, vertices):
            found["red"].append(list(vertices))
        elif is_clique(blue, vertices):
            found["blue"].append(list(vertices))

    payload = {
        "method": "independent-adjacency-bitset-clique-enumeration",
        "vertices": ORDER,
        "five_subsets_examined": total,
        "example_6_1": {
            "red_count": len(found["red"]),
            "blue_count": len(found["blue"]),
            "red_k5s": found["red"],
            "blue_k5s": found["blue"],
        },
    }
    if extra_blue_edges:
        payload["example_6_2"] = {
            "extra_blue_edges": [list(edge) for edge in extra_blue_edges],
            "red_count": len(found["red"]),
            "blue_count": len(found["blue"]),
            "red_k5s": found["red"],
            "blue_k5s": found["blue"],
        }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["result_sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload


def main() -> None:
    example_61 = enumerate_k5s()
    example_62 = enumerate_k5s(((21, 22),))
    print(json.dumps({"example_6_1": example_61, "example_6_2": example_62}, indent=2))


if __name__ == "__main__":
    main()
