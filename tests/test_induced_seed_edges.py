from __future__ import annotations

import pytest

from rre.discovery import induced_seed_edges
from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    edge_flip_delta_k5_native,
    native_available,
)
from rre.verify import verify_graph


def test_induced_k30_seed_is_valid_and_relabelled() -> None:
    source = Graph.from_edges(
        42,
        [(u, v) for u in range(42) for v in range(u + 1, 42) if (u * 17 + v * 31) % 7 < 3],
    )
    # This fixture is not assumed valid: use a known valid source for the invariant.
    source = Graph.from_edges(42, [(u, v) for u in range(42) for v in range(u + 1, 42)
                                  if u < 21 and v >= 21])
    assert verify_graph(source)["valid"]
    selected = list(range(5, 35))
    edges = induced_seed_edges(source, selected)
    seed = Graph.from_edges(30, edges)
    assert verify_graph(seed)["valid"]
    expected = {
        (selected.index(u), selected.index(v))
        for u, v in source.edges()
        if u in selected and v in selected
    }
    assert set(edges) == expected


def test_induced_seed_rejects_invalid_selection() -> None:
    source = Graph.from_edges(42, [])
    with pytest.raises(ValueError, match="30 distinct"):
        induced_seed_edges(source, list(range(29)))


@pytest.mark.skipif(not native_available(), reason="native extension is not installed")
def test_native_edge_flip_delta_matches_full_energy_difference() -> None:
    vertices = 9
    red_edges = [
        (u, v) for u in range(vertices) for v in range(u + 1, vertices)
        if (u * 13 + v * 7) % 5 < 2
    ]
    before = count_monochromatic_k5_native(vertices, red_edges)
    red = set(red_edges)
    for u in range(vertices):
        for v in range(u + 1, vertices):
            delta = edge_flip_delta_k5_native(vertices, red_edges, u, v)
            changed = set(red)
            edge = (u, v)
            if edge in changed:
                changed.remove(edge)
            else:
                changed.add(edge)
            after = count_monochromatic_k5_native(vertices, sorted(changed))
            assert delta == after - before
