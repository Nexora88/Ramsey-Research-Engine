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


def test_native_dfs_matches_python_search_when_available():
    if not native_available():
        return
    from rre.native import search_r55_candidate_native
    from rre.search import search_r55_candidate
    from rre.graph import Graph

    for vertices in range(5, 9):
        for symmetry in (False, True):
            expected = search_r55_candidate(
                vertices, node_limit=100_000, symmetry_breaking=symmetry,
            )
            actual = search_r55_candidate_native(
                vertices, node_limit=100_000, symmetry_breaking=symmetry,
            )
            assert actual["status"] == expected.status
            assert actual["decision_nodes"] == expected.decision_nodes
            assert actual["pruned_branches"] == expected.pruned_branches
            assert actual["symmetry_breaking"] is symmetry
            if expected.graph is None:
                assert actual["red_edges"] == []
            else:
                graph = Graph.from_edges(vertices, actual["red_edges"])
                assert graph.digest() == expected.graph.digest()
