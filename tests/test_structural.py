import pytest

from rre.graph import Graph
from rre.structural import (
    R45_MAX_NEIGHBORHOOD_EDGES,
    analyze_graph_degrees,
    order_constraints,
)


@pytest.mark.parametrize(
    ("n", "degree_min", "degree_max", "edge_min", "edge_max"),
    [
        (43, 18, 24, 387, 516),
        (44, 19, 24, 418, 528),
        (45, 20, 24, 450, 540),
    ],
)
def test_published_r45_degree_and_edge_bounds(n, degree_min, degree_max, edge_min, edge_max):
    bounds = order_constraints(n)
    assert bounds.minimum_degree == degree_min
    assert bounds.maximum_degree == degree_max
    assert bounds.minimum_neighbourhood_order == degree_min
    assert bounds.maximum_neighbourhood_order == degree_max
    assert bounds.minimum_red_edges == edge_min
    assert bounds.maximum_red_edges == edge_max


def test_order_bounds_reject_empty_or_invalid_orders():
    with pytest.raises(ValueError):
        order_constraints(0)
    with pytest.raises(ValueError, match="empty"):
        order_constraints(50)


def test_degree_analysis_checks_both_colours_and_edge_count():
    # K43 with red degree 18 everywhere: red edges = 387 and blue degree = 24.
    edges = []
    for vertex in range(43):
        for offset in range(1, 10):
            other = (vertex + offset) % 43
            edges.append((min(vertex, other), max(vertex, other)))
    graph = Graph.from_edges(43, edges)
    result = analyze_graph_degrees(graph)
    assert result["red_edge_count"] == 387
    assert result["red_edge_count_within_bound"] is True
    assert result["all_degree_necessities_satisfied"] is True
    assert result["red_degree_histogram"] == {"18": 43}
    assert result["blue_degree_histogram"] == {"24": 43}


def test_degree_analysis_reports_violation_without_claiming_ramsey_result():
    graph = Graph.from_edges(43, [])
    result = analyze_graph_degrees(graph)
    assert result["red_degree_violations"] == list(range(43))
    assert result["all_degree_necessities_satisfied"] is False
    assert "does not imply" in result["scope"]


def test_published_neighborhood_edge_maxima_include_all_k43_orders():
    assert R45_MAX_NEIGHBORHOOD_EDGES == {
        18: 85,
        19: 92,
        20: 100,
        21: 107,
        22: 114,
        23: 122,
        24: 132,
    }


def test_local_neighborhood_edge_claims_are_not_applied_to_invalid_graphs():
    graph = Graph.from_edges(43, [])
    result = analyze_graph_degrees(graph)
    assert result["neighborhood_edge_constraints_applicable"] is False
    assert result["neighborhood_edge_violations"] is None
    assert len(result["neighborhood_edge_analysis"]) == 43
