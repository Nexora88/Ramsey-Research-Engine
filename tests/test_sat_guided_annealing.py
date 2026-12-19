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


def test_incremental_k5_state_matches_full_recomputation_after_every_flip():
    from itertools import combinations

    from rre.edge_perturbation import monochromatic_k5s
    from rre.sat_guided_annealing import _IncrementalK5State

    graph = Graph.from_edges(8, [(u, v) for u, v in combinations(range(8), 2)
                                 if (u * 7 + v * 3) % 4 in (0, 1)])
    state = _IncrementalK5State(graph)
    for edge in combinations(range(8), 2):
        changes = state.propose(edge)
        state.commit(edge, changes)
        assert len(state.violations) == len(monochromatic_k5s(state.graph))
        assert state.support == __import__("collections").Counter(
            pair for _, vertices in monochromatic_k5s(state.graph)
            for pair in combinations(vertices, 2)
        )
