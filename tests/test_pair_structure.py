from itertools import combinations

from rre.graph import Graph
from rre.pair_structure import analyze_pair_common_neighborhoods
from rre.verify import verify_graph


def test_pair_common_neighborhood_characterization_matches_k5_verifier_exhaustively():
    n = 5
    pairs = tuple(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        edges = [edge for index, edge in enumerate(pairs) if mask & (1 << index)]
        graph = Graph.from_edges(n, edges)
        pair_report = analyze_pair_common_neighborhoods(graph)
        exact_report = verify_graph(graph)
        assert pair_report["all_pair_constraints_satisfied"] is exact_report["valid"]


def test_pair_profiles_cover_all_43_vertex_pairs():
    # Empty graph is invalid (blue K5), but all 903 pairs are still audited.
    graph = Graph.from_edges(43, [])
    report = analyze_pair_common_neighborhoods(graph)
    assert report["pairs_checked"] == 903
    assert report["all_pair_constraints_satisfied"] is False
    assert report["violations"]
    assert "equivalent" in report["scope"]


def test_pair_common_neighborhoods_accept_a_valid_small_coloring():
    # C5 red, its complement blue: no monochromatic triangle, hence no K5.
    edges = [(i, (i + 1) % 5) for i in range(5)]
    graph = Graph.from_edges(5, edges)
    report = analyze_pair_common_neighborhoods(graph)
    assert report["all_pair_constraints_satisfied"] is True
    assert report["violations"] == []
