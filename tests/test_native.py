from rre.graph import Graph
from rre.native import find_monochromatic_k5, native_available
from rre.verify import find_monochromatic_k5 as python_find


def test_native_backend_status_is_boolean():
    assert isinstance(native_available(), bool)


def test_native_matches_python_reference_when_available():
    if not native_available():
        return
    cases = [
        Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)]),
        Graph.from_edges(5, []),
        Graph.from_edges(5, [(i, (i + 1) % 5) for i in range(5)]),
        Graph.from_edges(10, [(u, v) for u in range(10) for v in range(u + 1, 10)
                              if (u * 11 + v * 7) % 4 == 0]),
    ]
    for graph in cases:
        expected = python_find(graph)
        actual = find_monochromatic_k5(list(graph.adjacency))
        assert actual == expected
