#!/usr/bin/env python3
"""Exhaustively audit the K_43 colouring described in Ge et al., Example 6.2."""

from __future__ import annotations

import itertools
import json
from collections.abc import Iterable

ORDER = 43
RED_LENGTHS = frozenset({1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21})
CHANGED_EDGES = frozenset(
    tuple(sorted((i, (i + 1) % ORDER)))
    for i in (4, 5, 6, 7, 13, 14, 15, 16, 23, 24, 30, 33, 39, 40, 41)
) | {(11, 32)}


def monochromatic_k5s(
    extra_blue_edges: Iterable[tuple[int, int]] = (),
) -> dict[str, list[list[int]]]:
    """Return every red and blue K5 in the fully specified 43-vertex colouring."""
    flips = set(CHANGED_EDGES)
    for u, v in extra_blue_edges:
        if not (0 <= u < ORDER and 0 <= v < ORDER and u != v):
            raise ValueError(f"invalid edge: {(u, v)}")
        flips.add(tuple(sorted((u, v))))

    colours = [[False] * ORDER for _ in range(ORDER)]
    for u in range(ORDER):
        for v in range(u + 1, ORDER):
            distance = min((v - u) % ORDER, (u - v) % ORDER)
            is_red = (distance in RED_LENGTHS) ^ ((u, v) in flips)
            colours[u][v] = colours[v][u] = is_red

    result: dict[str, list[list[int]]] = {"red": [], "blue": []}
    for vertices in itertools.combinations(range(ORDER), 5):
        first = colours[vertices[0]][vertices[1]]
        if all(colours[u][v] == first for u, v in itertools.combinations(vertices, 2)):
            result["red" if first else "blue"].append(list(vertices))
    return result


def main() -> None:
    example_61 = monochromatic_k5s()
    example_62 = monochromatic_k5s(((21, 22),))
    print(
        json.dumps(
            {
                "enumerated_5_subsets": 962598,
                "example_6_1": {
                    "red_count": len(example_61["red"]),
                    "blue_count": len(example_61["blue"]),
                    "red_k5s": example_61["red"],
                    "blue_k5s": example_61["blue"],
                },
                "example_6_2": {
                    "red_count": len(example_62["red"]),
                    "blue_count": len(example_62["blue"]),
                    "red_k5s": example_62["red"],
                    "blue_k5s": example_62["blue"],
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
