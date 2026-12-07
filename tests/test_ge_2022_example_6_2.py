from __future__ import annotations

import itertools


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
PAPER_REPORTED_EXAMPLE_6_2_BLUE_K5S = 8


def _is_blue(u: int, v: int, *, example_6_2: bool) -> bool:
    edge = (min(u, v), max(u, v))
    distance = abs(u - v)
    distance = min(distance, 43 - distance)
    return (
        distance in BLUE_CYCLIC_DISTANCES
        or edge in EXOO_42_RED_TO_BLUE
        or (example_6_2 and edge == EXAMPLE_6_2_EXTRA_BLUE)
    )


def _monochromatic_k5s(*, example_6_2: bool) -> dict[str, list[tuple[int, ...]]]:
    result: dict[str, list[tuple[int, ...]]] = {"red": [], "blue": []}
    for vertices in itertools.combinations(range(43), 5):
        blue_edges = sum(
            _is_blue(u, v, example_6_2=example_6_2)
            for u, v in itertools.combinations(vertices, 2)
        )
        if blue_edges == 10:
            result["blue"].append(vertices)
        elif blue_edges == 0:
            result["red"].append(vertices)
    return result


def test_ge_2022_example_6_1_exhaustive_count_matches_paper():
    # Example 6.1: all C(43, 5) = 962,598 five-vertex subsets.
    cliques = _monochromatic_k5s(example_6_2=False)
    assert len(cliques["red"]) == 4
    assert len(cliques["blue"]) == 9


def test_ge_2022_example_6_2_exhaustive_count_and_extra_witnesses():
    # Example 6.2 adds the blue edge (21,22) to the Example 6.1 colouring.
    cliques = _monochromatic_k5s(example_6_2=True)
    example_6_1 = _monochromatic_k5s(example_6_2=False)

    assert sum(map(len, cliques.values())) == 12
    assert cliques["red"] == [(0, 1, 2, 22, 23)]
    assert len(cliques["blue"]) == 11
    assert len(example_6_1["blue"]) == 9
    assert set(example_6_1["blue"]).issubset(set(cliques["blue"]))
    assert len(cliques["blue"]) != PAPER_REPORTED_EXAMPLE_6_2_BLUE_K5S

    # The paper reports eight blue K5s in Example 6.2, but all nine blue
    # K5s listed in Example 6.1 survive the additional recolouring. The
    # extra edge creates
    # two further blue K5s not in that list.
    assert (13, 16, 17, 21, 22) in cliques["blue"]
    assert (16, 17, 21, 22, 25) in cliques["blue"]
