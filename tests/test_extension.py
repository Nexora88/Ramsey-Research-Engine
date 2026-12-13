from io import StringIO
from itertools import product
from pathlib import Path

import pytest

from rre.extension import (
    _append_guarded_cardinality,
    build_extension_cnf,
    write_extension_dimacs,
)
from rre.graph import Graph
from rre.graph6 import decode_graph6_catalog
from rre.verify import verify_graph


def _extension_graph(core, assignment):
    edges = list(core.edges())
    edges.extend((u, core.n) for u, red in enumerate(assignment) if red)
    return Graph.from_edges(core.n + 1, edges)


def test_fixed_core_uses_only_new_vertex_edge_variables():
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    assert formula.variable_count == 4
    assert formula.variables == ((0, 4), (1, 4), (2, 4), (3, 4))
    assert formula.red_k4_count == 0
    assert formula.blue_k4_count == 1
    assert formula.clauses == ((1, 2, 3, 4),)
    assert formula.auxiliary_variable_count == 0
    assert formula.neighborhood_interval_constraints == 0


def test_extension_cnf_matches_graph_verifier_exhaustively():
    cores = [
        Graph.from_edges(4, []),
        Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4)]),
    ]
    for core in cores:
        assert verify_graph(core)["valid"]
        formula = build_extension_cnf(core)
        for bits in product((False, True), repeat=core.n):
            sat = all(
                any(bits[abs(lit) - 1] == (lit > 0) for lit in clause)
                for clause in formula.clauses
            )
            assert sat is verify_graph(_extension_graph(core, bits))["valid"]


def test_invalid_core_is_rejected():
    k5 = Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)])
    with pytest.raises(ValueError, match="not a valid"):
        build_extension_cnf(k5)


def test_dimacs_is_deterministic_and_declares_core_hash():
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    output = StringIO()
    write_extension_dimacs(formula, output)
    text = output.getvalue()
    assert f"p cnf 4 {formula.clause_count}" in text
    assert f"c core_sha256 {core.digest()}" in text
    assert text.endswith("1 2 3 4 0\n")



def test_guarded_sequential_counter_matches_cardinality_truth_table():
    pytest.importorskip("pysat.card")
    from pysat.solvers import Glucose4

    clauses = []
    top_id = _append_guarded_cardinality(
        clauses, [1, 2, 3, 4], lower=2, upper=3, guard=-5, top_id=5
    )
    assert top_id >= 5
    with Glucose4(bootstrap_with=clauses) as solver:
        for bits in product((False, True), repeat=4):
            for activate in (False, True):
                assumptions = [
                    index + 1 if bit else -(index + 1)
                    for index, bit in enumerate(bits)
                ]
                assumptions.append(5 if activate else -5)
                expected = not activate or 2 <= sum(bits) <= 3
                assert solver.solve(assumptions=assumptions) is expected

def test_k43_fixed_core_formula_adds_redundant_local_interval_constraints():
    pytest.importorskip("pysat.card")
    catalog_path = Path("data/mckay_r55_42some.graph6")
    records = decode_graph6_catalog(catalog_path.read_bytes())
    core = records[0]
    assert core.n == 42 and verify_graph(core)["valid"]

    baseline = build_extension_cnf(core, neighborhood_bounds=False)
    strengthened = build_extension_cnf(core, neighborhood_bounds=True)
    assert strengthened.neighborhood_interval_constraints > 0
    assert strengthened.variable_count >= baseline.variable_count
    assert strengthened.clause_count > baseline.clause_count
    assert strengthened.variables == baseline.variables
    assert strengthened.core_sha256 == baseline.core_sha256


def test_k43_strengthened_formula_preserves_every_sampled_extension_truth_value():
    pytest.importorskip("pysat.card")
    import random

    catalog_path = Path("data/mckay_r55_42some.graph6")
    core = decode_graph6_catalog(catalog_path.read_bytes())[0]
    baseline = build_extension_cnf(core, neighborhood_bounds=False)
    strengthened = build_extension_cnf(core, neighborhood_bounds=True)
    rng = random.Random(20261212)

    from pysat.solvers import Glucose4

    with Glucose4(bootstrap_with=list(strengthened.clauses)) as solver:
        for _ in range(64):
            bits = tuple(bool(rng.getrandbits(1)) for _ in range(core.n))
            graph_valid = verify_graph(_extension_graph(core, bits))["valid"]
            base_assignment = {i + 1: bits[i] for i in range(core.n)}
            # The baseline contains only edge variables and exactly encodes K5 avoidance.
            baseline_sat = all(
                any(base_assignment[abs(lit)] == (lit > 0) for lit in clause)
                for clause in baseline.clauses
            )
            assert baseline_sat is graph_valid

            # Existentially quantify the sequential-counter auxiliaries by asking
            # Glucose4 whether the strengthened CNF has an extension of this fixed
            # edge assignment. This checks that the added constraints do not remove
            # any genuine K43 extension on these sampled assignments.
            assumptions = [
                index + 1 if bit else -(index + 1)
                for index, bit in enumerate(bits)
            ]
            assert solver.solve(assumptions=assumptions) is graph_valid


def test_dimacs_header_counts_auxiliary_variables_and_constraints():
    pytest.importorskip("pysat.card")
    core = decode_graph6_catalog(Path("data/mckay_r55_42some.graph6").read_bytes())[0]
    formula = build_extension_cnf(core)
    output = StringIO()
    write_extension_dimacs(formula, output)
    text = output.getvalue()
    assert f"p cnf {formula.variable_count} {formula.clause_count}" in text
    assert f"c auxiliary_variables {formula.auxiliary_variable_count}" in text
    assert f"c neighborhood_interval_constraints {formula.neighborhood_interval_constraints}" in text


def test_k43_fixed_core_defaults_to_k4_only():
    pytest.importorskip("pysat.card")
    core = decode_graph6_catalog(Path("data/mckay_r55_42some.graph6").read_bytes())[0]
    formula = build_extension_cnf(core)
    assert formula.variable_count == 42
    assert formula.auxiliary_variable_count == 0
    assert formula.neighborhood_interval_constraints == 0
