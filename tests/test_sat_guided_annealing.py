from rre.graph import Graph
from rre.sat_guided_annealing import guided_anneal


def test_guided_annealing_is_seed_reproducible_and_independently_validated():
    graph = Graph.from_edges(5, [])
    first = guided_anneal(graph, steps=20, random_seed=7)
    second = guided_anneal(graph, steps=20, random_seed=7)
    assert first["best_graph_sha256"] == second["best_graph_sha256"]
    assert first["best_energy"] == second["best_energy"]
    assert first["verification"]["valid"] is (first["best_energy"] == 0)
    assert first["feedback_semantics"] == "measured edge weights only; not an UNSAT core"


def test_guided_annealing_accepts_explicit_sat_feedback_weights():
    graph = Graph.from_edges(5, [])
    result = guided_anneal(graph, steps=10, sat_feedback=[((0, 1), 4.0)])
    assert result["sat_feedback_edge_count"] == 1
