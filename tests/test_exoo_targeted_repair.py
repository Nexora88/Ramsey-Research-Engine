from itertools import combinations, product

from rre.graph import Graph
from rre.repair_cnf import build_compact_repair_formula
from rre.sat import build_r55_cnf, verify_boolean_model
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



def test_compact_repair_cnf_matches_full_formula_under_fixed_edges():
    # The only initial red K5 is on vertices 0..4. Moving vertex 0 hits it;
    # edge (5, 6) remains fixed red, while all other non-incident edges are
    # fixed blue. The compact formula must exactly equal the full formula
    # after substituting those fixed edge colours.
    graph = Graph.from_edges(7, [*combinations(range(5), 2), (5, 6)])
    compact = build_compact_repair_formula(graph, [0], priority_groups=[(0, 1, 2, 3, 4)])
    full = build_r55_cnf(7, symmetry_breaking=False)

    assert compact.variable_count == 6
    assert compact.variable_count < full.variable_count
    assert compact.fixed_red_edges == ((5, 6),)
    assert compact.fixed_edge_count == 15
    assert compact.clause_count == len(set(compact.clauses))

    compact_ids = {edge: index for index, edge in enumerate(compact.variables, 1)}
    full_assignment_ids = {edge: index for index, edge in enumerate(full.variables, 1)}
    for values in product((False, True), repeat=compact.variable_count):
        compact_assignment = {
            index: value for index, value in enumerate(values, 1)
        }
        full_assignment = {}
        for edge, full_index in full_assignment_ids.items():
            if edge in compact_ids:
                full_assignment[full_index] = compact_assignment[compact_ids[edge]]
            else:
                u, v = edge
                full_assignment[full_index] = bool(graph.adjacency[u] & (1 << v))
        assert verify_boolean_model(compact, compact_assignment) == verify_boolean_model(
            full, full_assignment
        )


def test_compact_repair_rejects_a_movable_set_that_leaves_a_fixed_k5():
    graph = Graph.from_edges(7, [*combinations(range(5), 2), (5, 6)])
    try:
        build_compact_repair_formula(graph, [6])
    except ValueError as exc:
        assert "fixed red K5" in str(exc)
    else:
        raise AssertionError("a fixed monochromatic K5 must make the repair impossible")
