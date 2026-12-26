from itertools import combinations

from rre.graph import Graph
from rre.landscape import monochromatic_k5_energy


def test_exact_energy_counts_red_and_blue_k5_separately():
    red_k5 = Graph.from_edges(5, combinations(range(5), 2))
    blue_k5 = Graph.from_edges(5, [])
    mixed = Graph.from_edges(5, [(0, 1), (0, 2), (1, 2), (3, 4)])
    assert monochromatic_k5_energy(red_k5) == 1
    assert monochromatic_k5_energy(blue_k5) == 1
    assert monochromatic_k5_energy(mixed) == 0


def test_exact_energy_counts_all_monochromatic_k5_subsets():
    red = list(combinations(range(6), 2))
    graph = Graph.from_edges(6, red)
    assert monochromatic_k5_energy(graph) == 6
