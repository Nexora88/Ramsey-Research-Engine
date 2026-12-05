from rre.graph import Graph
from rre.native import find_k5, native_available
from rre.verify import _find_clique


def test_native_backend_status_is_boolean():
    assert isinstance(native_available(), bool)


def test_native_matches_python_reference_when_available():
    if not native_available():
        return
    cases = [
        Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)]),
        Graph.from_edges(8, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
        Graph.from_edges(10, [(u, v) for u in range(10) for v in range(u + 1, 10)
                              if (u * 11 + v * 7) % 4 == 0]),
    ]
    for graph in cases:
        expected = _find_clique(graph.adjacency, 5)
        actual = find_k5(list(graph.adjacency))
        assert (actual is not None) == (expected is not None)
        if actual is not None:
            assert len(actual) == 5
            assert all(graph.adjacency[u] & (1 << v)
                       for i, u in enumerate(actual) for v in actual[i + 1:])
