from __future__ import annotations

import itertools
from collections import Counter


BLUE_CYCLIC_DISTANCES = frozenset({3, 4, 5, 6, 8, 9, 11, 15, 17, 19})
EXOO_42_RED_TO_BLUE = frozenset(
    {
        (4, 5), (5, 6), (6, 7), (7, 8),
        (13, 14), (14, 15), (15, 16), (16, 17),
        (23, 24), (24, 25), (30, 31), (33, 34),
        (39, 40), (40, 41), (41, 42), (11, 32),
    }
)
EXAMPLE_6_2_EXTRA_BLUE = (21, 22)


def _is_blue(u: int, v: int) -> bool:
    edge = (min(u, v), max(u, v))
    distance = abs(u - v)
    distance = min(distance, 43 - distance)
    return (
        distance in BLUE_CYCLIC_DISTANCES
        or edge in EXOO_42_RED_TO_BLUE
        or edge == EXAMPLE_6_2_EXTRA_BLUE
    )


def _monochromatic_k5s() -> dict[str, list[tuple[int, ...]]]:
    result: dict[str, list[tuple[int, ...]]] = {"red": [], "blue": []}
    for vertices in itertools.combinations(range(43), 5):
        blue_edges = sum(
            _is_blue(u, v) for u, v in itertools.combinations(vertices, 2)
        )
        if blue_edges == 10:
            result["blue"].append(vertices)
        elif blue_edges == 0:
            result["red"].append(vertices)
    return result


def test_ge_2022_example_6_2_exhaustive_count_and_extra_witnesses():
    # Enumerates every one of C(43, 5) = 962,598 five-vertex subsets.
    cliques = _monochromatic_k5s()

    assert sum(map(len, cliques.values())) == 12
    assert cliques["red"] == [(0, 1, 2, 22, 23)]
    assert len(cliques["blue"]) == 11

    # The paper's Example 6.1 lists nine blue K5s. Example 6.2 adds
    # edge (21,22), which creates two further blue K5s not in that list.
    assert (13, 16, 17, 21, 22) in cliques["blue"]
    assert (16, 17, 21, 22, 25) in cliques["blue"]
