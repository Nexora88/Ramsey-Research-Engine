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
    with pytest.raises(ValueError, match="integers"):
        Graph.from_edges(3, [(True, 2)])
    with pytest.raises(ValueError, match="non-negative integer"):
        Graph.from_edges(True, [])


def test_rejects_mutable_or_non_integer_adjacency():
    with pytest.raises(ValueError, match="immutable tuple"):
        Graph([0, 0])  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="invalid adjacency"):
        Graph((False,))


def test_rejects_asymmetric_matrix():
    with pytest.raises(ValueError):
        Graph.from_adjacency_matrix([[0, 1], [0, 0]])


def test_rejects_bool_matrix_entries():
    with pytest.raises(ValueError, match="integer 0 or 1"):
        Graph.from_adjacency_matrix([[0, True], [True, 0]])
