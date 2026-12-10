from math import comb

import pytest

from rre.lp import check_k43_excess_relaxation, k43_vertex_excess_interval
from rre.structural import R45_MAX_NEIGHBORHOOD_EDGES, R45_MIN_NEIGHBORHOOD_EDGES


def test_published_r45_edge_extrema_are_transcribed_for_orders_18_to_24():
    assert R45_MIN_NEIGHBORHOOD_EDGES == {
        18: 50, 19: 57, 20: 68, 21: 77, 22: 88, 23: 101, 24: 116,
    }
    assert R45_MAX_NEIGHBORHOOD_EDGES == {
        18: 85, 19: 92, 20: 100, 21: 107, 22: 114, 23: 122, 24: 132,
    }


@pytest.mark.parametrize(
    ("degree", "dual_order", "dual_min", "dual_max", "excess_min", "excess_max"),
    [
        (18, 24, 144, 160, -8, 94),
        (19, 23, 131, 152, -17, 95),
        (20, 22, 117, 143, -26, 90),
        (21, 21, 103, 133, -29, 91),
        (22, 20, 90, 122, -26, 90),
        (23, 19, 79, 114, -17, 95),
        (24, 18, 68, 103, -8, 94),
    ],
)
def test_k43_vertex_excess_interval_against_independent_integer_arithmetic(
    degree, dual_order, dual_min, dual_max, excess_min, excess_max
):
    interval = k43_vertex_excess_interval(degree)
    # Independent transcription/formula check; no helper from rre.lp is used.
    table_min = {18: 50, 19: 57, 20: 68, 21: 77, 22: 88, 23: 101, 24: 116}
    table_max = {18: 85, 19: 92, 20: 100, 21: 107, 22: 114, 23: 122, 24: 132}
    b = 42 - degree
    assert dual_order == b
    assert dual_min == comb(b, 2) - table_max[b]
    assert dual_max == comb(b, 2) - table_min[b]
    expected_min = 2 * (dual_min - table_max[degree]) - degree * (43 - 2 * degree)
    expected_max = 2 * (dual_max - table_min[degree]) - degree * (43 - 2 * degree)
    assert interval.doubled_excess_min == expected_min == excess_min
    assert interval.doubled_excess_max == expected_max == excess_max


def test_every_k43_degree_class_interval_straddles_zero():
    for degree in range(18, 25):
        interval = k43_vertex_excess_interval(degree)
        assert interval.doubled_excess_min < 0 < interval.doubled_excess_max


def test_k43_lp_relaxation_enforces_handshake_lemma():
    result = check_k43_excess_relaxation([21] * 43)
    assert result["handshake_feasible"] is False
    assert result["lp_relaxation_feasible"] is False


def test_k43_lp_relaxation_reports_exact_edge_sum_and_its_weakness():
    result = check_k43_excess_relaxation([22] * 43)
    assert result["handshake_feasible"] is True
    assert result["degree_sum"] == 946
    assert result["red_edges_implied_by_degrees"] == 473
    assert result["doubled_excess_lower_bound"] == 43 * -26
    assert result["doubled_excess_upper_bound"] == 43 * 90
    assert result["lp_relaxation_feasible"] is True
    assert result["relaxation_is_non_pruning_for_admissible_degree_classes"] is True
    assert "does not prune any" in result["scope"]


def test_k43_lp_rejects_wrong_order_and_out_of_range_degrees():
    with pytest.raises(ValueError, match="43"):
        check_k43_excess_relaxation([21] * 42)
    with pytest.raises(ValueError, match="18..24"):
        check_k43_excess_relaxation([17] + [21] * 42)
