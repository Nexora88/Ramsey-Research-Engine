from itertools import combinations

from rre.exoo import exoo_cyclic_k43
from rre.graph import Graph
from scripts.run_exoo_targeted_repair import enumerate_violations, make_instance


def test_small_complete_red_k5_is_reported_exactly():
    graph = Graph.from_edges(5, combinations(range(5), 2))
    violations, critical = enumerate_violations(graph)
    assert violations == [{"color": "red", "vertices": [0, 1, 2, 3, 4]}]
    assert critical == [0, 1, 2, 3, 4]


def test_exoo_cyclic_seed_has_expected_critical_scope():
    graph = exoo_cyclic_k43()
    violations, critical = enumerate_violations(graph)
    formula, clauses, free_edges, fixed = make_instance(graph)
    assert len(violations) == 43
    assert len(critical) == 43
    assert len(free_edges) == 903
    assert len(fixed) == 0
    assert len(clauses) == formula.clause_count
