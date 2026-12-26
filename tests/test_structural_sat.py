from pathlib import Path

import pytest

from rre.graph import Graph
from rre.graph6 import decode_graph6_catalog
from rre.structural_sat import (
    build_k43_structural_extension_cnf,
    neighbourhood_interval_cut,
)


def test_k43_structural_cnf_adds_degree_cardinality_constraints():
    pytest.importorskip("pysat.card")
    catalog_path = Path(__file__).resolve().parents[1] / "data" / "mckay_r55_42some.graph6"
    source = decode_graph6_catalog(catalog_path.read_bytes())[0]
    formula = build_k43_structural_extension_cnf(source)
    assert formula.source_formula.source_graph_sha256 == source.digest()
    assert formula.minimum_new_vertex_degree == 18
    assert formula.maximum_new_vertex_degree == 24
    assert formula.variable_count >= 42
    assert formula.clause_count > formula.source_formula.clause_count
    assert b"minimum_new_vertex_degree 18" in formula.dimacs()
    assert b"maximum_new_vertex_degree 24" in formula.dimacs()


def test_lazy_neighbourhood_interval_cut_blocks_the_exact_bad_assignment():
    core = Graph.from_edges(42, [])
    assignment = {vertex + 1: vertex < 18 for vertex in range(42)}
    cut = neighbourhood_interval_cut(core, assignment)
    assert cut is not None
    assert len(cut) == 42
    assert cut == tuple(
        -variable if assignment[variable] else variable
        for variable in range(1, 43)
    )


def test_lazy_neighbourhood_interval_cut_returns_none_when_no_known_interval_applies():
    core = Graph.from_edges(42, [])
    assignment = {vertex + 1: vertex < 17 for vertex in range(42)}
    assert neighbourhood_interval_cut(core, assignment) is None


def test_sequential_counter_interval_encoding_matches_exhaustive_small_oracle():
    from itertools import product

    pytest.importorskip("pysat.solvers")
    from pysat.solvers import Solver

    from rre.structural_sat import encode_cardinality_interval

    literals = (1, 2, 3, 4, 5)
    clauses, variable_count = encode_cardinality_interval(
        literals, 2, 3, top_id=5,
    )
    assert variable_count >= 5
    with Solver(name="glucose4", bootstrap_with=clauses) as solver:
        for values in product((False, True), repeat=5):
            assumptions = [
                variable if value else -variable
                for variable, value in zip(literals, values, strict=True)
            ]
            assert solver.solve(assumptions=assumptions) == (2 <= sum(values) <= 3)
