"""Third, direct-matrix exhaustive audit of Ge et al. (2022), Examples 6.1–6.2.

Unlike the bitset implementation, this version stores explicit red/blue
adjacency matrices and checks all ten unordered pairs in each 5-set.
"""
from __future__ import annotations

import hashlib
import itertools
import json

N = 43
RED_LENGTHS = frozenset({1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21})
FLIPPED_RED_TO_BLUE = frozenset(
    tuple(sorted((i, (i + 1) % N)))
    for i in (4, 5, 6, 7, 13, 14, 15, 16, 23, 24, 30, 33, 39, 40, 41)
) | {(11, 32)}
EXAMPLE_62_EXTRA_BLUE = (21, 22)


def make_matrices(extra_blue: tuple[int, int] | None = None):
    red = [[False] * N for _ in range(N)]
    blue = [[False] * N for _ in range(N)]
    flips = set(FLIPPED_RED_TO_BLUE)
    if extra_blue is not None:
        u, v = extra_blue
        if not (0 <= u < N and 0 <= v < N and u != v):
            raise ValueError(f"invalid extra edge: {extra_blue}")
        flips.add(tuple(sorted((u, v))))

    for u in range(N):
        for v in range(u + 1, N):
            distance = min((v - u) % N, (u - v) % N)
            is_red = distance in RED_LENGTHS
            if (u, v) in flips:
                is_red = False
            if is_red:
                red[u][v] = red[v][u] = True
            else:
                blue[u][v] = blue[v][u] = True
    return red, blue


def all_pairs_are_one_colour(matrix, vertices: tuple[int, ...]) -> bool:
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            if not matrix[vertices[i]][vertices[j]]:
                return False
    return True


def enumerate_example(extra_blue: tuple[int, int] | None = None):
    red, blue = make_matrices(extra_blue)
    red_sets: list[list[int]] = []
    blue_sets: list[list[int]] = []
    examined = 0
    for vertices in itertools.combinations(range(N), 5):
        examined += 1
        if all_pairs_are_one_colour(red, vertices):
            red_sets.append(list(vertices))
        if all_pairs_are_one_colour(blue, vertices):
            blue_sets.append(list(vertices))

    result = {
        "method": "explicit-adjacency-matrix-and-ten-pair-check",
        "vertices": N,
        "five_subsets_examined": examined,
        "red_count": len(red_sets),
        "blue_count": len(blue_sets),
        "red_k5s": red_sets,
        "blue_k5s": blue_sets,
        "red_lengths": sorted(RED_LENGTHS),
        "red_to_blue_edge_flips": [list(e) for e in sorted(FLIPPED_RED_TO_BLUE)],
        "additional_blue_edge": list(extra_blue) if extra_blue else None,
    }
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    result["result_sha256"] = hashlib.sha256(canonical).hexdigest()
    return result


def main() -> None:
    print(json.dumps({
        "example_6_1": enumerate_example(),
        "example_6_2": enumerate_example(EXAMPLE_62_EXTRA_BLUE),
    }, indent=2))


if __name__ == "__main__":
    main()
