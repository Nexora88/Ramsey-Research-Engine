from rre.graph import Graph
from scripts.run_k43_multicandidate_repair import (
    best_hitting_set,
    build_repair_cnf,
    greedy_hitting_set,
    movable_edge_count,
)


def test_seeded_greedy_hitting_set_covers_every_hyperedge():
    groups = [
        (0, 1, 2, 3, 4),
        (0, 5, 6, 7, 8),
        (0, 9, 10, 11, 12),
        (13, 14, 15, 16, 17),
        (13, 18, 19, 20, 21),
    ]
    first = greedy_hitting_set(groups, seed=42)
    second = greedy_hitting_set(groups, seed=42)
    assert first == second
    assert all(set(group).intersection(first) for group in groups)


def test_movable_edge_count_for_order_43():
    assert movable_edge_count(43, list(range(8))) == 308
    assert movable_edge_count(43, list(range(10))) == 375
    assert movable_edge_count(43, list(range(18))) == 603


def test_best_hitting_set_respects_requested_size_and_coverage():
    groups = [(0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (0, 9, 10, 11, 12)]
    selected = best_hitting_set(
        groups, trials=20, seed=7, min_vertices=1, max_vertices=5
    )
    assert selected is not None
    assert 1 <= len(selected) <= 5
    assert all(set(group).intersection(selected) for group in groups)


def test_repair_cnf_uses_only_edges_incident_to_movable_vertices(tmp_path):
    graph = Graph.from_edges(5, list(__import__("itertools").combinations(range(5), 2)))
    violations = [(0, 1, 2, 3, 4)]
    cnf, variable_edges, edge_to_var = build_repair_cnf(
        graph, [0], violations, tmp_path
    )
    assert len(variable_edges) == 4
    assert len(edge_to_var) == 4
    assert len(cnf.clauses) == 1
