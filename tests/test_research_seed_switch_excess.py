from __future__ import annotations

from rre.graph import Graph

from scripts.audit_angeltveit_mckay_excess_identity import enumerate_order
from scripts.run_multi_switch_discovery import alternating_cycles, red_degrees, switch_cycles


def test_angeltveit_mckay_excess_identity_exhaustive_through_order_five() -> None:
    for order in range(1, 6):
        result = enumerate_order(order)
        assert result["identity_holds_for_all_checked"]
        assert result["labelled_graphs_checked"] == 1 << (order * (order - 1) // 2)


def test_multi_cycle_alternating_switch_preserves_every_red_degree() -> None:
    # The 4-cycle 0-1-2-3-0 alternates red, blue, red, blue.
    graph = Graph.from_edges(6, [(0, 1), (2, 3), (4, 5)])
    cycles = alternating_cycles(graph)
    cycle = next(
        candidate for candidate in cycles
        if set(candidate) == {(0, 1), (1, 2), (2, 3), (0, 3)}
    )
    switched = switch_cycles(graph, (cycle,))
    assert red_degrees(switched) == red_degrees(graph)
    assert switched.edge_count == graph.edge_count
    assert switched.digest() != graph.digest()


def test_multi_cycle_switch_rejects_overlapping_cycles() -> None:
    graph = Graph.from_edges(6, [(0, 1), (2, 3), (4, 5)])
    cycles = alternating_cycles(graph)
    assert cycles
    try:
        switch_cycles(graph, (cycles[0], cycles[0]))
    except ValueError as exc:
        assert "vertex-disjoint" in str(exc)
    else:
        raise AssertionError("overlapping switch cycles were accepted")
