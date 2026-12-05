from itertools import combinations, product

import pytest

from rre.graph import Graph
from rre.sat import build_r55_cnf, to_dimacs, to_smt2, verify_boolean_model
from rre.search import canonicalize_coloring
from rre.verify import verify_graph


def test_cnf_dimensions_and_variable_order():
    formula = build_r55_cnf(6)
    assert formula.variable_count == 15
    assert formula.clause_count == 12
    assert formula.variables == tuple(combinations(range(6), 2))
    assert all(len(clause) == 10 for clause in formula.clauses)


def test_cnf_matches_graph_verifier_for_every_k6_coloring():
    formula = build_r55_cnf(6)
    for bits in product((False, True), repeat=formula.variable_count):
        assignment = {index + 1: value for index, value in enumerate(bits)}
        red_edges = [edge for edge, is_red in zip(formula.variables, bits, strict=True) if is_red]
        graph_result = verify_graph(Graph.from_edges(6, red_edges))["valid"]
        assert verify_boolean_model(formula, assignment) is graph_result


def test_k5_formula_forbids_only_the_two_monochromatic_colorings():
    formula = build_r55_cnf(5)
    assert formula.variable_count == 10
    assert formula.clause_count == 2
    satisfying = sum(
        verify_boolean_model(formula, {i + 1: value for i, value in enumerate(bits)})
        for bits in product((False, True), repeat=10)
    )
    assert satisfying == 1022


def test_small_orders_have_a_valid_assignment():
    for vertices in range(5):
        formula = build_r55_cnf(vertices)
        assignment = {i + 1: False for i in range(formula.variable_count)}
        assert verify_boolean_model(formula, assignment)


def test_model_requires_complete_boolean_assignment():
    formula = build_r55_cnf(5)
    with pytest.raises(ValueError):
        verify_boolean_model(formula, {})
    with pytest.raises(TypeError):
        verify_boolean_model(formula, {i: 0 for i in range(1, 11)})


def test_dimacs_is_deterministic_and_has_correct_header():
    formula = build_r55_cnf(5)
    text = to_dimacs(formula)
    assert "p cnf 10 2\n" in text
    assert text == to_dimacs(formula)
    assert "c var 1 edge 0 1" in text


def test_smt2_emits_two_constraints_per_five_set():
    text = to_smt2(6)
    assert text.count("(assert ") == 12
    assert "(check-sat)" in text
    assert "(get-model)" not in text


@pytest.mark.parametrize("vertices", [2, 3, 5, 6])
def test_root_row_symmetry_keeps_a_representative_of_every_coloring_orbit(vertices):
    """Every coloring canonicalizes into a model of the reduced CNF."""
    variables = tuple(combinations(range(vertices), 2))
    formula = build_r55_cnf(vertices, symmetry_breaking=True)
    assert formula.clause_count == (
        (2 * __import__("math").comb(vertices, 5) if vertices >= 5 else 0)
        + vertices - 1
    )
    for colors in product((False, True), repeat=len(variables)):
        unrestricted_assignment = {
            index + 1: (not color)
            for index, color in enumerate(colors)
        }
        if not verify_boolean_model(build_r55_cnf(vertices), unrestricted_assignment):
            continue
        canonical = canonicalize_coloring(
            vertices, tuple(1 if color else 0 for color in colors)
        )
        assignment = {
            index + 1: (color == 0)
            for index, color in enumerate(canonical)
        }
        assert verify_boolean_model(formula, assignment)


def test_root_row_symmetry_is_opt_in_and_dimacs_declares_it():
    unrestricted = build_r55_cnf(6)
    reduced = build_r55_cnf(6, symmetry_breaking=True)
    assert not unrestricted.symmetry_breaking
    assert reduced.symmetry_breaking
    assert reduced.clause_count == unrestricted.clause_count + 5
    assert "c symmetry_breaking true\n" in to_dimacs(reduced)


def test_symmetry_flag_must_be_boolean():
    with pytest.raises(TypeError):
        build_r55_cnf(6, symmetry_breaking=1)
