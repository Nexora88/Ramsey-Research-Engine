from itertools import combinations

from rre.sms_integration import build_sms_k5_dimacs, sms_edge_variable


def test_sms_edge_variable_order_matches_upper_triangle_rowwise():
    assert [sms_edge_variable(4, *edge) for edge in combinations(range(4), 2)] == [
        1, 2, 3, 4, 5, 6
    ]


def test_sms_k5_dimacs_contains_exact_ramsey_clauses_and_units():
    dimacs, metadata = build_sms_k5_dimacs(
        5, force_red_edges=tuple(combinations(range(5), 2))
    )
    lines = dimacs.splitlines()
    assert lines[0] == "p cnf 10 22"
    assert metadata["ramsey_clauses"] == 2
    assert metadata["total_clauses"] == 22
    assert all(f"{i} 0" in lines for i in range(1, 11))
    assert all(f"-{i}" in lines[1] for i in range(1, 11))
    assert all(f"{i}" in lines[2] for i in range(1, 11))
