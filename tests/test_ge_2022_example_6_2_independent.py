"""Independent bitset recount of Ge et al. (2022), Examples 6.1 and 6.2."""
from itertools import combinations

ORDER = 43
RED_LENGTHS = frozenset({1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21})
FLIPS = {(4, 5), (5, 6), (6, 7), (7, 8), (13, 14), (14, 15), (15, 16), (16, 17), (23, 24), (24, 25), (30, 31), (33, 34), (39, 40), (40, 41), (41, 42), (11, 32)}

def recount(extra_flip=None):
    red = [0] * ORDER
    flips = set(FLIPS)
    if extra_flip is not None:
        flips.add(tuple(sorted(extra_flip)))
    for u in range(ORDER):
        for v in range(u + 1, ORDER):
            distance = min(v - u, ORDER - (v - u))
            if (distance in RED_LENGTHS) != ((u, v) in flips):
                red[u] |= 1 << v
                red[v] |= 1 << u
    red_k5, blue_k5 = [], []
    for vertices in combinations(range(ORDER), 5):
        pairs = tuple(combinations(vertices, 2))
        if all((red[u] >> v) & 1 for u, v in pairs):
            red_k5.append(vertices)
        if all(not ((red[u] >> v) & 1) for u, v in pairs):
            blue_k5.append(vertices)
    return red_k5, blue_k5

def test_example_61_independent_recount_matches_published_counts():
    red, blue = recount()
    assert len(red) == 4
    assert blue == [
        (0, 6, 11, 15, 32),
        (0, 6, 11, 17, 32),
        (0, 8, 11, 17, 32),
        (0, 11, 15, 26, 32),
        (0, 11, 17, 26, 32),
        (0, 11, 17, 28, 32),
        (0, 11, 26, 32, 35),
        (0, 11, 26, 32, 37),
        (0, 11, 28, 32, 37),
    ]

def test_example_62_independent_recount_finds_eleven_blue_k5s():
    red, blue = recount((21, 22))
    assert red == [(0, 1, 2, 22, 23)]
    assert blue == [
        (0, 6, 11, 15, 32),
        (0, 6, 11, 17, 32),
        (0, 8, 11, 17, 32),
        (0, 11, 15, 26, 32),
        (0, 11, 17, 26, 32),
        (0, 11, 17, 28, 32),
        (0, 11, 26, 32, 35),
        (0, 11, 26, 32, 37),
        (0, 11, 28, 32, 37),
        (13, 16, 17, 21, 22),
        (16, 17, 21, 22, 25),
    ]