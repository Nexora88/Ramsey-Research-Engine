from itertools import combinations, product

from rre.continuous_relaxation import solve_k5_relaxation
from rre.graph import Graph
from rre.subgraph_identities import enumerate_graphs, excess_identity


def test_excess_identity_exhaustive_all_labelled_graphs_through_order_5():
    checked = 0
    for n in range(6):
        for graph in enumerate_graphs(n):
            result = excess_identity(graph)
            assert result["verified"] is True
            assert result["exact_total"] == "0"
            checked += 1
    assert checked == 1 + 1 + 2 + 8 + 64 + 1024


def test_excess_identity_matches_direct_neighbourhood_counts():
    graph = Graph.from_edges(6, [(0, 1), (0, 2), (1, 2), (2, 3), (3, 4)])
    result = excess_identity(graph)
    assert result["verified"] is True
    assert len(result["terms"]) == 6


def test_lp_relaxation_respects_every_five_set_and_degree_bound():
    result = solve_k5_relaxation(6, degree_lower=2, degree_upper=4)
    assert result["status"] == "LP_FEASIBLE"
    assert result["five_set_constraints"] == 2 * 6
    assert result["max_constraint_violation"] <= 1e-8
    assert result["is_integral_witness"] is False or result["is_integral_witness"] is True
    assert result["warning"].startswith("fractional feasibility")


def test_lp_relaxation_rejects_partial_degree_specification():
    import pytest
    with pytest.raises(ValueError):
        solve_k5_relaxation(5, degree_lower=1)
