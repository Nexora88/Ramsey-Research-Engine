from io import StringIO
from itertools import product

import pytest

from rre.extension import build_extension_cnf, write_extension_dimacs
from rre.graph import Graph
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
    assert text.endswith("1 2 3 4 0\\n")
