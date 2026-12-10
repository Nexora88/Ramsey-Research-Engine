from itertools import combinations

from rre.graph import Graph
from rre.sat import build_r55_cnf
from scripts.run_exoo_targeted_repair import enumerate_violations


def test_small_complete_red_k5_is_reported_exactly():
    graph = Graph.from_edges(5, combinations(range(5), 2))
    violations, critical = enumerate_violations(graph)
    assert violations == [{"color": "red", "vertices": [0, 1, 2, 3, 4]}]
    assert critical == [0, 1, 2, 3, 4]


def test_unrestricted_k43_encoding_has_903_edge_variables():
    formula = build_r55_cnf(43, symmetry_breaking=False)
    assert formula.variable_count == 903
    assert formula.clause_count == 2 * 962598
    assert formula.symmetry_breaking is False


def test_kissat_exit_code_zero_is_unknown_not_backend_error():
    from scripts.run_exoo_targeted_repair import classify_kissat_fallback_exit

    assert classify_kissat_fallback_exit(0, "s UNKNOWN") == "unknown"
    assert classify_kissat_fallback_exit(0, "") == "unknown"
    assert classify_kissat_fallback_exit(1, "unexpected failure") == "backend_error"
