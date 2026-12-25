"""Regression tests for valid induced seeds and independent annealing-energy audit."""
from __future__ import annotations

import pytest

from rre.discovery import _count_monochromatic_k5_python, _induced_subgraph_edges
from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    native_available,
    simulated_annealing_k5_native,
)


def test_induced_seed_is_exact_relabelled_subgraph() -> None:
    cycle = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)])
    vertices = [3, 1, 2, 0]
    edges = _induced_subgraph_edges(cycle, vertices)
    assert sorted(edges) == [(0, 2), (0, 3), (1, 2), (1, 3)]
    assert Graph.from_edges(4, edges).edge_count == 4


def test_induced_seed_rejects_duplicate_or_out_of_range_vertices() -> None:
    graph = Graph.from_edges(5, [])
    with pytest.raises(ValueError, match="unique"):
        _induced_subgraph_edges(graph, [0, 1, 1])
    with pytest.raises(ValueError, match="outside"):
        _induced_subgraph_edges(graph, [0, 5])


@pytest.mark.skipif(not native_available(), reason="compiled RRE native extension is unavailable")
@pytest.mark.parametrize(
    ("vertices", "edges", "expected"),
    [
        (5, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2),
             (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)], 1),
        (5, [], 1),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)], 0),
    ],
)
def test_annealing_energy_matches_separate_exact_counter(
    vertices: int, edges: list[tuple[int, int]], expected: int,
) -> None:
    python_exact = _count_monochromatic_k5_python(vertices, edges)
    exact = count_monochromatic_k5_native(vertices, edges)
    annealing = simulated_annealing_k5_native(
        vertices, edges, iterations=0, seed=17,
    )
    assert python_exact == expected
    assert exact == python_exact
    assert annealing["initial_energy"] == exact
    assert annealing["best_energy"] == exact
