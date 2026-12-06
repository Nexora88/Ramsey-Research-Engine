from itertools import combinations

from rre.exoo import exoo_k43_seed_family
from rre.verify import verify_graph


def _monochromatic_k5_counts(graph):
    red = graph.adjacency
    full = (1 << graph.n) - 1
    blue = tuple((~row) & full & ~(1 << i) for i, row in enumerate(red))
    red_count = blue_count = 0
    for vertices in combinations(range(graph.n), 5):
        mask = sum(1 << vertex for vertex in vertices)
        red_clique = all((red[vertex] & mask).bit_count() == 4 for vertex in vertices)
        blue_clique = all((blue[vertex] & mask).bit_count() == 4 for vertex in vertices)
        red_count += int(red_clique)
        blue_count += int(blue_clique)
    return red_count, blue_count


def test_exoo_2022_k43_variations_match_published_multiplicities():
    seeds = dict(exoo_k43_seed_family())
    assert set(seeds) == {
        "exoo-cyclic-43",
        "exoo-same-flips-no-deletion",
        "exoo-same-flips-plus-21-22",
    }
    assert _monochromatic_k5_counts(seeds["exoo-cyclic-43"]) == (43, 0)
    assert _monochromatic_k5_counts(seeds["exoo-same-flips-no-deletion"]) == (4, 9)
    assert _monochromatic_k5_counts(seeds["exoo-same-flips-plus-21-22"]) == (1, 11)


def test_exoo_seed_family_is_deterministic_and_not_mislabeled_as_witness():
    first = exoo_k43_seed_family()
    second = exoo_k43_seed_family()
    assert [(name, graph.digest()) for name, graph in first] == [
        (name, graph.digest()) for name, graph in second
    ]
    assert all(not verify_graph(graph)["valid"] for _, graph in first)
