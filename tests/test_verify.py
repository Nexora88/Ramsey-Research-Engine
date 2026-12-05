from rre.graph import Graph
from rre.verify import verify_graph


def test_complete_k5_is_red_clique():
    graph = Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)])
    result = verify_graph(graph)
    assert result["valid"] is False
    assert result["monochromatic_k5"]["color"] == "red"


def test_empty_k5_is_blue_clique():
    result = verify_graph(Graph.from_edges(5, []))
    assert result["valid"] is False
    assert result["monochromatic_k5"]["color"] == "blue"


def test_c5_has_no_monochromatic_k5():
    graph = Graph.from_edges(5, [(i, (i + 1) % 5) for i in range(5)])
    assert verify_graph(graph)["valid"] is True


def test_small_random_graphs_are_deterministic():
    for seed in range(10):
        edges = [(u, v) for u in range(8) for v in range(u + 1, 8)
                 if ((u * 17 + v * 31 + seed * 13) % 7) < 3]
        graph = Graph.from_edges(8, edges)
        first, second = verify_graph(graph), verify_graph(graph)
        assert first["valid"] == second["valid"]
        assert first["graph_sha256"] == second["graph_sha256"]
