from __future__ import annotations

import random

import pytest

from rre.discovery import induced_seed_edges
from rre.extension import load_mckay_cores
from rre.graph import Graph
from rre.native import count_monochromatic_k5_native, native_available
from rre.source_guided import (
    count_monochromatic_k5_python,
    induced_prefix,
    swap_alternating_cycle,
)
from rre.verify import verify_graph


def test_induced_k30_to_k42_prefixes_preserve_source_colouring() -> None:
    source = load_mckay_cores()[0]
    ordering = list(range(30)) + list(range(30, 42))
    for order in range(30, 43):
        prefix = induced_prefix(source, ordering, order)
        assert prefix.n == order
        assert verify_graph(prefix)["valid"]
        assert count_monochromatic_k5_python(prefix) == 0


@pytest.mark.skipif(not native_available(), reason="native extension is not installed")
def test_python_exact_energy_matches_native_on_seeded_small_graphs() -> None:
    rng = random.Random(20261225)
    for order in range(5, 13):
        edges = [
            (u, v) for u in range(order) for v in range(u + 1, order)
            if rng.getrandbits(1)
        ]
        graph = Graph.from_edges(order, edges)
        assert count_monochromatic_k5_python(graph) == count_monochromatic_k5_native(
            order, [tuple(edge) for edge in graph.edges()]
        )


def test_alternating_cycle_swap_changes_only_four_cycle_edges() -> None:
    # Red edges ab and cd; blue edges bc and da form an alternating 4-cycle.
    graph = Graph.from_edges(4, [(0, 1), (2, 3)])
    changed = swap_alternating_cycle(graph, (0, 1, 2, 3))
    assert set(map(tuple, changed.edges())) == {(1, 2), (0, 3)}
    assert set(map(tuple, graph.edges())) == {(0, 1), (2, 3)}
