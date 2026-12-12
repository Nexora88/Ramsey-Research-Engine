from rre.core_generators import (
    circulant_candidate_count,
    circulant_graph,
    generate_circulant_cores,
)
from rre.verify import find_monochromatic_k5


def test_circulant_distance_sets_are_vertex_transitive_candidates():
    graph = circulant_graph(6, (1,))
    assert graph.n == 6
    assert graph.edge_count == 6
    assert find_monochromatic_k5(graph) is None


def test_k20_to_k24_candidate_space_sizes_are_explicit():
    assert [circulant_candidate_count(n) for n in range(20, 25)] == [
        1024, 1024, 2048, 2048, 4096
    ]


def test_generator_returns_only_independently_verified_k5_free_graphs():
    graphs = list(generate_circulant_cores(
        8, max_candidates=16, max_cores=5, canonical_deduplicate=False
    ))
    assert graphs
    assert all(graph.n == 8 and find_monochromatic_k5(graph) is None for graph in graphs)
