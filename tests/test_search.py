from rre.search import search_r55_candidate
from rre.verify import verify_graph


def test_search_returns_a_valid_candidate_for_small_order():
    result = search_r55_candidate(6)
    assert result.status == "found"
    assert result.graph is not None
    assert verify_graph(result.graph)["valid"] is True


def test_color_swap_symmetry_break_keeps_a_candidate():
    reduced = search_r55_candidate(5, symmetry_breaking=True)
    full = search_r55_candidate(5, symmetry_breaking=False)
    assert reduced.status == "found"
    assert full.status == "found"
    assert reduced.graph is not None
    assert full.graph is not None
    assert verify_graph(reduced.graph)["valid"] is True
    assert verify_graph(full.graph)["valid"] is True


def test_node_limit_is_reported_as_inconclusive():
    result = search_r55_candidate(8, node_limit=1)
    assert result.status == "budget_exhausted"
    assert result.graph is None
    assert result.decision_nodes == 1


def test_invalid_search_parameters_are_rejected():
    import pytest

    with pytest.raises(ValueError):
        search_r55_candidate(-1)
    with pytest.raises(ValueError):
        search_r55_candidate(5, node_limit=0)
    with pytest.raises(TypeError):
        search_r55_candidate(5, symmetry_breaking=1)
