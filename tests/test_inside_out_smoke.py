"""Smoke tests for the inside-out Ramsey core pipeline."""

from rre.core_expansion import expand_one_vertex
from rre.graph import Graph
from rre.inside_out import sample_induced_seeds
from rre.verify import find_monochromatic_k5


def test_inside_out_seed_and_complete_small_extension_smoke() -> None:
    # A tiny valid two-colouring: one red edge, all other edges blue.
    source = Graph.from_edges(5, [(0, 1)])
    assert find_monochromatic_k5(source) is None

    seeds = sample_induced_seeds(
        [source],
        seed_order=5,
        samples_per_source=4,
        random_seed=55_2026,
    )
    assert seeds
    assert all(seed.graph.n == 5 for seed in seeds)
    assert all(seed.source_graph_sha256 == source.digest() for seed in seeds)
    assert all(find_monochromatic_k5(seed.graph) is None for seed in seeds)

    batch = expand_one_vertex(
        source,
        target_order=6,
        red_degree_bounds=None,
        start_mask=0,
        max_masks=None,
    )
    assert batch.complete
    assert batch.masks_examined == 1 << source.n
    assert batch.rejected_degree == 0
    assert batch.rejected_k5 + len(batch.accepted_graphs) == batch.masks_total
    assert all(find_monochromatic_k5(child) is None for child in batch.accepted_graphs)
