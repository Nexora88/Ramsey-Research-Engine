from __future__ import annotations

import pytest

from rre.vertex_switch_discovery import switch_cut
from rre.graph import Graph
from rre.verify import verify_graph


def test_single_vertex_switch_toggles_only_crossing_edges():
    graph = Graph.from_edges(4, [(0, 1), (0, 2), (1, 2)])
    switched = switch_cut(graph, {0})
    assert switched.edges() == [[0, 3], [1, 2]]
    assert switch_cut(switched, {0}) == graph


def test_cut_switch_rejects_invalid_vertices():
    graph = Graph.from_edges(3, [])
    with pytest.raises(ValueError, match="invalid vertex"):
        switch_cut(graph, {3})


def test_switch_candidate_is_always_a_well_formed_graph():
    graph = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3)])
    candidate = switch_cut(graph, {0, 2})
    assert candidate.n == graph.n
    assert candidate == switch_cut(candidate, {0, 2})
    assert verify_graph(candidate)["valid"] is True
