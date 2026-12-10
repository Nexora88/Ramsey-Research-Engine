from itertools import product

import pytest

from rre.graph import Graph
from rre.sat_expansion import build_extension_cnf, reconstruct_extension
from rre.verify import verify_graph


def test_empty_four_vertex_core_extension_cnf_matches_all_masks():
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    assert formula.variable_count == 4
    assert formula.clause_count == 1
    assert formula.clauses == ((1, 2, 3, 4),)
    for values in product((False, True), repeat=4):
        assignment = {i + 1: value for i, value in enumerate(values)}
        satisfies = all(any(assignment[abs(lit)] == (lit > 0) for lit in clause)
                        for clause in formula.clauses)
        if satisfies:
            child = reconstruct_extension(core, formula, assignment)
            assert child.n == 5
        else:
            # The sole rejected mask is the all-blue K5 completion.
            red_edges = [tuple(edge) for edge in core.edges()]
            red_edges.extend((v, core.n) for v in range(core.n) if assignment[v + 1])
            candidate = Graph.from_edges(core.n + 1, red_edges)
            assert not verify_graph(candidate)["valid"]


def test_red_k4_generates_clause_for_new_vertex_to_avoid_red_k5():
    core = Graph.from_edges(4, [(u, v) for u in range(4) for v in range(u + 1, 4)])
    formula = build_extension_cnf(core)
    assert formula.clauses == ((-1, -2, -3, -4),)


def test_blue_k4_generates_clause_for_new_vertex_to_avoid_blue_k5():
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    assert formula.clauses == ((1, 2, 3, 4),)


def test_extension_formula_binds_exact_source_hash():
    core = Graph.from_edges(4, [])
    other = Graph.from_edges(4, [(0, 1)])
    formula = build_extension_cnf(core)
    with pytest.raises(ValueError, match="does not belong"):
        reconstruct_extension(other, formula, {1: False, 2: False, 3: False, 4: False})
