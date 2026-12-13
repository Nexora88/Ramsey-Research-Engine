from __future__ import annotations

from scripts.reproduce_angeltveit_mckay_toy import (
    exact_local_excess_minima,
    toy_gluing_enumeration,
)


def test_exact_local_excess_bounds_match_the_four_degree_classes() -> None:
    rows = exact_local_excess_minima()
    assert set(rows) == {21, 22, 23, 24}
    assert {degree: row["minimum_contribution"] for degree, row in rows.items()} == {
        21: 1, 22: 1, 23: 1, 24: 1,
    }


def test_toy_pointed_graph_gluing_enumerates_all_cross_edge_completions() -> None:
    result = toy_gluing_enumeration()
    assert result["completion_count"] == 16
    assert result["valid_completions"] == 15
    assert result["invalid_completions"] == 1
    invalid = [row for row in result["records"] if not row["valid"]]
    assert invalid[0]["red_k5s"] == [["k", "x1", "x2", "y1", "y2"]]
    assert invalid[0]["blue_k5s"] == []
