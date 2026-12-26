from itertools import combinations

from rre.decomposition_benchmark import (
    audit_pointed_neighbourhood_pieces,
    compare_decomposition_methods,\n    compare_gauthier_split_with_edge_gluing,
    pointed_neighbourhood_pieces,
)
from rre.graph import Graph


def test_pointed_neighbourhood_decomposition_covers_both_colours_at_every_root():
    graph = Graph.from_edges(5, [(0, 1), (1, 2), (3, 4)])
    pieces = pointed_neighbourhood_pieces(graph)
    audit = audit_pointed_neighbourhood_pieces(graph, pieces)
    assert len(pieces) == 10
    assert audit["coverage_complete"]
    assert not audit["missing"]
    assert not audit["extra"]
    assert not audit["mismatches"]


def test_common_interface_reports_distinct_finite_coverage_domains():
    left = Graph.from_edges(4, combinations(range(4), 2))
    right = Graph.from_edges(4, combinations(range(4), 2))
    report = compare_decomposition_methods(
        Graph.from_edges(5, []), left, right, 3,
    )
    assert report["pointed"]["coverage_complete"]
    assert report["pointed"]["pieces_or_assignments"] == 10
    assert report["edge_gluing"]["coverage_complete"]
    assert report["edge_gluing"]["pieces_or_assignments"] == 2
    assert report["edge_gluing"]["valid_candidates"] == 1
    assert len(report["result_sha256"]) == 64
    assert "different finite objects" in report["interpretation"]


def test_gauthier_transverse_cnf_matches_edge_gluing_on_complete_toy_space():
    # The side conditions hold: the blue side is red K4, the red side is blue K4.
    blue_side = Graph.from_edges(4, combinations(range(4), 2))
    red_side = Graph.from_edges(4, [])
    report = compare_gauthier_split_with_edge_gluing(
        blue_side, red_side, max_transverse_variables=16,
    )
    assert report["same_valid_completion_set"]
    assert report["gauthier_cnf_valid_completions"] == report["edge_gluing_valid_completions"]
    assert report["total_assignments"] == 2**16
