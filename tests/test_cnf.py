from itertools import combinations
from pathlib import Path

import pytest

from rre.cnf import (
    export_ramsey_55_dimacs,
    iter_ramsey_55_clauses,
    ramsey_55_clause_count,
    variable_for_edge,
)
from rre.graph import Graph
from rre.verify import verify_graph


def _assignment_satisfies(clauses: list[tuple[int, ...]], mask: int) -> bool:
    def literal_is_true(literal: int) -> bool:
        value = bool(mask & (1 << (abs(literal) - 1)))
        return value if literal > 0 else not value

    return all(any(literal_is_true(literal) for literal in clause)
               for clause in clauses)


def test_edge_variables_are_one_based_lexicographic_and_unique():
    actual = [variable_for_edge(5, u, v) for u, v in combinations(range(5), 2)]
    assert actual == list(range(1, 11))


def test_rejects_invalid_vertex_and_edge_inputs():
    with pytest.raises(ValueError):
        variable_for_edge(True, 0, 1)
    with pytest.raises(ValueError):
        variable_for_edge(5, 2, 2)
    with pytest.raises(ValueError):
        list(iter_ramsey_55_clauses(-1))


def test_clause_count_and_order_for_one_five_set():
    clauses = list(iter_ramsey_55_clauses(5))
    assert len(clauses) == 2
    assert len(clauses[0]) == len(clauses[1]) == 10
    assert clauses[0] == tuple(-value for value in clauses[1])
    assert ramsey_55_clause_count(4) == 0
    assert ramsey_55_clause_count(6) == 12


def test_cnf_truth_table_matches_independent_graph_verifier_for_all_five_vertex_graphs():
    clauses = list(iter_ramsey_55_clauses(5))
    pairs = list(combinations(range(5), 2))
    for mask in range(1 << len(pairs)):
        edges = [pair for bit, pair in enumerate(pairs) if mask & (1 << bit)]
        graph = Graph.from_edges(5, edges)
        assert _assignment_satisfies(clauses, mask) is verify_graph(graph)["valid"]


def test_dimacs_export_is_deterministic_and_has_exact_header(tmp_path: Path):
    first = tmp_path / "first.cnf"
    second = tmp_path / "second.cnf"
    result_a = export_ramsey_55_dimacs(6, first)
    result_b = export_ramsey_55_dimacs(6, second)
    assert result_a == result_b
    lines = first.read_text(encoding="ascii").splitlines()
    assert lines[0] == "p cnf 15 12"
    assert len(lines) == 13
    assert result_a["dimacs_sha256"] == result_b["dimacs_sha256"]
