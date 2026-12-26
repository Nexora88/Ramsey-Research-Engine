from itertools import combinations

import pytest

from rre.graph import Graph
from rre.k42_moves import (
    apply_four_cycle_switch,
    apply_kempe_cycle_switch,
    apply_multi_edge_perturbation,
)
from rre.verify import verify_graph


def _red_degrees(graph: Graph) -> tuple[int, ...]:
    return tuple(row.bit_count() for row in graph.adjacency)


def test_four_cycle_switch_preserves_every_red_degree_and_is_involutive():
    # The cycle 0-1-2-3-0 alternates red, blue, red, blue.
    graph = Graph.from_edges(4, [(0, 1), (2, 3)])
    switched = apply_four_cycle_switch(graph, 0, 1, 2, 3)
    assert _red_degrees(switched) == _red_degrees(graph)
    assert switched == Graph.from_edges(4, [(1, 2), (0, 3)])
    assert apply_four_cycle_switch(switched, 0, 1, 2, 3) == graph


def test_kempe_cycle_switch_supports_longer_alternating_cycles():
    cycle = (0, 1, 2, 3, 4, 5)
    red = [(0, 1), (2, 3), (4, 5)]
    graph = Graph.from_edges(6, red)
    switched = apply_kempe_cycle_switch(graph, cycle)
    assert _red_degrees(switched) == _red_degrees(graph)
    assert verify_graph(switched)["valid"] is True
    assert apply_kempe_cycle_switch(switched, cycle) == graph


@pytest.mark.parametrize(
    "cycle",
    [
        (0, 1, 2),
        (0, 1, 2, 3, 4),
        (0, 1, 2, 1),
        (0, 1, 2, 5),
    ],
)
def test_kempe_cycle_switch_rejects_invalid_or_non_alternating_cycles(cycle):
    graph = Graph.from_edges(6, [(0, 1), (2, 3)])
    with pytest.raises(ValueError):
        apply_kempe_cycle_switch(graph, cycle)


def test_multi_edge_perturbation_toggles_exactly_the_requested_edges():
    graph = Graph.from_edges(5, [(0, 1), (2, 3)])
    changed = apply_multi_edge_perturbation(graph, [(1, 0), (3, 4), (0, 4)])
    assert changed == Graph.from_edges(5, [(2, 3), (3, 4), (0, 4)])
    assert len(list(combinations(range(5), 2))) == 10


def test_multi_edge_perturbation_rejects_duplicate_or_invalid_edges():
    graph = Graph.from_edges(5, [])
    with pytest.raises(ValueError, match="repeat"):
        apply_multi_edge_perturbation(graph, [(0, 1), (1, 0)])
    with pytest.raises(ValueError):
        apply_multi_edge_perturbation(graph, [(0, 5)])


def test_alternating_cycle_sampler_returns_only_valid_alternating_cycles():
    import random

    from rre.k42_moves import sample_alternating_cycle

    graph = Graph.from_edges(4, [(0, 1), (2, 3)])
    cycle = sample_alternating_cycle(graph, 4, random.Random(20261226))
    assert cycle is not None
    colours = [
        bool(graph.adjacency[cycle[i]] & (1 << cycle[(i + 1) % len(cycle)]))
        for i in range(len(cycle))
    ]
    assert all(colours[i] != colours[(i + 1) % len(colours)] for i in range(len(colours)))


def test_alternating_cycle_sampler_bounded_failure_is_not_exception():
    import random

    from rre.k42_moves import sample_alternating_cycle

    graph = Graph.from_edges(6, list(combinations(range(6), 2)))
    assert sample_alternating_cycle(graph, 4, random.Random(1), attempts=8) is None


def test_exhaustive_alternating_cycle_enumerator_finds_both_unoriented_four_cycles():
    from rre.k42_moves import enumerate_alternating_cycles

    graph = Graph.from_edges(4, [(0, 1), (2, 3)])
    cycles, report = enumerate_alternating_cycles(graph, 4)
    assert cycles == ((0, 1, 2, 3), (0, 1, 3, 2))
    assert report["exhaustive"] is True
    assert report["alternating_cycles"] == 2
    assert report["visited_dfs_branches"] > 0


def test_exhaustive_alternating_cycle_enumerator_prunes_monochrome_graph():
    from rre.k42_moves import enumerate_alternating_cycles

    graph = Graph.from_edges(6, list(combinations(range(6), 2)))
    cycles, report = enumerate_alternating_cycles(graph, 4)
    assert cycles == ()
    assert report["alternating_cycles"] == 0
    assert report["exhaustive"] is True


def test_exhaustive_alternating_cycle_enumerator_is_unique_under_reversal():
    from rre.k42_moves import enumerate_alternating_cycles

    graph = Graph.from_edges(6, [(0, 1), (2, 3), (4, 5)])
    cycles, report = enumerate_alternating_cycles(graph, 6)
    assert len(cycles) == len(set(cycles))
    assert all(len(cycle) == 6 and len(set(cycle)) == 6 for cycle in cycles)
    assert all(cycle[0] == min(cycle) and cycle[1] < cycle[-1] for cycle in cycles)
    for cycle in cycles:
        colours = [
            bool(graph.adjacency[cycle[i]] & (1 << cycle[(i + 1) % len(cycle)]))
            for i in range(len(cycle))
        ]
        assert all(colours[i] != colours[(i + 1) % len(cycle)] for i in range(len(cycle)))
    assert report["alternating_cycles"] == len(cycles)
