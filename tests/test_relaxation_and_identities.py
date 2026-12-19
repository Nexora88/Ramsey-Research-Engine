from rre.continuous_relaxation import round_lp_solution, solve_k5_relaxation
from rre.graph import Graph
from rre.subgraph_identities import enumerate_graphs, excess_identity


def test_excess_identity_exhaustive_all_labelled_graphs_through_order_6():
    checked = 0
    for n in range(7):
        for graph in enumerate_graphs(n):
            result = excess_identity(graph)
            assert result["verified"] is True
            assert result["exact_total"] == "0"
            checked += 1
    assert checked == 1 + 1 + 2 + 8 + 64 + 1024 + 32768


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
    assert all(0.0 <= value <= 1.0 for _, _, value in result["edge_values"])
    assert result["warning"].startswith("fractional feasibility")


def test_lp_relaxation_rejects_partial_degree_specification():
    import pytest

    with pytest.raises(ValueError):
        solve_k5_relaxation(5, degree_lower=1)



def test_lp_rounding_records_only_independently_verified_witnesses():
    relaxation = solve_k5_relaxation(6, degree_lower=2, degree_upper=4)
    rounded = round_lp_solution(relaxation, thresholds=(0.4, 0.5, 0.6))
    assert len(rounded["candidates"]) == 3
    assert rounded["verified_witness_found"] is any(
        item["verification"]["valid"] for item in rounded["candidates"]
    )
    assert "heuristic" in rounded["interpretation"]
