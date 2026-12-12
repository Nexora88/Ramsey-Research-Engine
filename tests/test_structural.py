import pytest

from rre.graph import Graph
from rre.structural import (
    R45_MAX_NEIGHBORHOOD_EDGES,
    R45_MIN_NEIGHBORHOOD_EDGES,
    analyze_graph_degrees,
    neighborhood_edge_interval,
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


def test_published_neighborhood_edge_intervals_cover_k43_orders():
    assert R45_MIN_NEIGHBORHOOD_EDGES == {
        18: 50, 19: 57, 20: 68, 21: 77, 22: 88, 23: 101, 24: 116,
    }
    assert R45_MAX_NEIGHBORHOOD_EDGES == {
        18: 85, 19: 92, 20: 100, 21: 107, 22: 114, 23: 122, 24: 132,
    }
    assert all(
        neighborhood_edge_interval(order) == (
            R45_MIN_NEIGHBORHOOD_EDGES[order],
            R45_MAX_NEIGHBORHOOD_EDGES[order],
        )
        for order in range(18, 25)
    )


@pytest.mark.parametrize(
    ("order", "edges", "expected"),
    [
        (18, 49, "below"),
        (18, 50, "inside"),
        (18, 85, "inside"),
        (18, 86, "above"),
        (24, 115, "below"),
        (24, 116, "inside"),
        (24, 132, "inside"),
        (24, 133, "above"),
    ],
)
def test_neighborhood_edge_interval_classifies_both_bounds(order, edges, expected):
    interval = neighborhood_edge_interval(order)
    assert interval is not None
    minimum, maximum = interval
    actual = "below" if edges < minimum else "above" if edges > maximum else "inside"
    assert actual == expected


def test_neighborhood_edge_interval_is_undefined_outside_published_table():
    assert neighborhood_edge_interval(17) is None
    assert neighborhood_edge_interval(25) is None
    with pytest.raises(ValueError):
        neighborhood_edge_interval(-1)


def test_local_neighborhood_edge_claims_are_not_applied_to_invalid_graphs():
    graph = Graph.from_edges(43, [])
    result = analyze_graph_degrees(graph)
    assert result["neighborhood_edge_constraints_applicable"] is False
    assert result["neighborhood_edge_violations"] is None
    assert len(result["neighborhood_edge_analysis"]) == 43

def test_verified_premise_activates_lower_and_upper_local_checks(monkeypatch):
    # Synthetic plumbing test: the verifier is stubbed so this deliberately
    # non-Ramsey graph exercises the conditional interval-reporting branch.
    import rre.structural as structural

    edges = [(0, vertex) for vertex in range(1, 19)]
    graph = Graph.from_edges(43, edges)
    monkeypatch.setattr(structural, "verify_graph", lambda _graph: {"valid": True})
    result = structural.analyze_graph_degrees(graph)
    assert result["neighborhood_edge_constraints_applicable"] is True
    violations = result["neighborhood_edge_violations"]
    assert isinstance(violations, list)
    assert {
        (item["vertex"], item["colour"], item["bound"])
        for item in violations
    } >= {(0, "red", "lower"), (0, "blue", "upper")}
