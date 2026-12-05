import pytest

from rre.graph import Graph


def test_edges_and_hash_are_deterministic():
    graph = Graph.from_edges(4, [(0, 1), (2, 3)])
    assert graph.edge_count == 2
    assert graph.edges() == [[0, 1], [2, 3]]
    assert graph.digest() == Graph.from_edges(4, [(2, 3), (0, 1)]).digest()


def test_rejects_bad_edges():
    with pytest.raises(ValueError):
        Graph.from_edges(3, [(0, 3)])
    with pytest.raises(ValueError):
        Graph.from_edges(3, [(1, 1)])


def test_rejects_asymmetric_matrix():
    with pytest.raises(ValueError):
        Graph.from_adjacency_matrix([[0, 1], [0, 0]])


def test_rejects_self_loop_matrix():
    with pytest.raises(ValueError):
        Graph.from_adjacency_matrix([[1]])
