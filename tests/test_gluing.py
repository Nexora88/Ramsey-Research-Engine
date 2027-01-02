from itertools import combinations

import pytest

from rre.gluing import (
    audit_pointed_overlap,
    enumerate_edge_gluings,
    excess_identity,
    excess_lower_bound_from_exception_caps,
)
from rre.graph import Graph


def test_excess_identity_exhaustively_for_every_graph_through_order_five():
    n = 5
    pairs = tuple(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        edges = [edge for index, edge in enumerate(pairs) if mask & (1 << index)]
        assert excess_identity(Graph.from_edges(n, edges))["identity_holds"]


def test_paper_excess_exception_arithmetic_reproduces_positive_margin():
    assert excess_lower_bound_from_exception_caps(46, 4, 4, 5) == 6
    assert excess_lower_bound_from_exception_caps(46, 0, 0, 5) == 46


def test_edge_gluing_enumerates_every_cross_edge_assignment_and_rejects_k5():
    # Two red K4s overlap in a red K3. The only free edge joins their
    # exclusive vertices. Red creates a red K5; blue avoids both colours K5.
    left = Graph.from_edges(4, combinations(range(4), 2))
    right = Graph.from_edges(4, combinations(range(4), 2))
    glued = list(enumerate_edge_gluings(left, right, 3))
    assert len(glued) == 1
    assert glued[0].n == 5
    assert glued[0].edge_count == 9


def test_gluing_requires_identical_overlap_and_bounded_enumeration():
    left = Graph.from_edges(4, [(0, 1)])
    right = Graph.from_edges(4, [])
    with pytest.raises(ValueError, match="identical"):
        list(enumerate_edge_gluings(left, right, 2))

    dense_left = Graph.from_edges(6, [])
    dense_right = Graph.from_edges(6, [])
    with pytest.raises(ValueError, match="limit"):
        list(enumerate_edge_gluings(dense_left, dense_right, 0, max_free_edges=16))



def test_pointed_overlap_audit_covers_both_colours_at_every_shared_root():
    left = Graph.from_edges(5, [(0, 1), (1, 2), (3, 4)])
    right = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3)])
    audit = audit_pointed_overlap(left, right, 3)
    assert audit["expected_pointed_records"] == 6
    assert audit["left_pointed_records"] == 6
    assert audit["right_pointed_records"] == 6
    assert audit["coverage_complete_on_labelled_overlap"]


def test_pointed_overlap_audit_rejects_colour_mismatch():
    left = Graph.from_edges(4, [(0, 1)])
    right = Graph.from_edges(4, [])
    audit = audit_pointed_overlap(left, right, 2)
    assert not audit["all_labelled_pointed_records_match"]
    assert not audit["coverage_complete_on_labelled_overlap"]


def test_edge_gluing_assignment_audit_counts_valid_and_rejected_masks():
    from rre.gluing import audit_edge_gluing_space

    left = Graph.from_edges(4, combinations(range(4), 2))
    right = Graph.from_edges(4, combinations(range(4), 2))
    report = audit_edge_gluing_space(left, right, 3)
    assert report["total_assignments"] == 2
    assert report["assignments_evaluated"] == 2
    assert report["valid_k5_free_gluings"] == 1
    assert report["rejected_assignments"] == 1
    assert report["coverage_complete"] is True
    assert len(report["assignment_transcript_sha256"]) == 64
