import pytest

from rre.structured import (
    bicirculant_22_22,
    circulant_graph,
    random_regular_graph,
    sample_bicirculant_22_22,
    sample_circulant_graphs,
)
from rre.verify import verify_graph


def test_43_vertex_circulant_has_even_red_degree():
    graph = circulant_graph(43, [1, 3, 7, 12])
    assert graph.n == 43
    assert {row.bit_count() for row in graph.adjacency} == {8}


def test_circulant_rejects_invalid_distance():
    with pytest.raises(ValueError):
        circulant_graph(43, [0])
    with pytest.raises(ValueError):
        circulant_graph(43, [22])


def test_21_regular_on_43_vertices_is_impossible_by_parity():
    with pytest.raises(ValueError, match="even"):
        random_regular_graph(43, 21, seed=1)


def test_44_vertex_21_regular_candidate_is_verified():
    graph = random_regular_graph(44, 21, seed=17)
    assert graph.n == 44
    assert {row.bit_count() for row in graph.adjacency} == {21}
    assert verify_graph(graph)["vertices"] == 44


def test_bicirculant_22_plus_22_block_shape_and_cross_degree():
    graph = bicirculant_22_22(
        left_distances=[1], right_distances=[1, 2], cross_offsets=[0, 3]
    )
    assert graph.n == 44
    for vertex in range(22):
        assert (graph.adjacency[vertex] >> 22).bit_count() == 2
    for vertex in range(22, 44):
        assert (graph.adjacency[vertex] & ((1 << 22) - 1)).bit_count() == 2
    assert verify_graph(graph)["vertices"] == 44


def test_bicirculant_rejects_bad_offset():
    with pytest.raises(ValueError):
        bicirculant_22_22(cross_offsets=[22])


def test_sampling_is_reproducible():
    first = [g.digest() for _, g in sample_circulant_graphs(43, trials=4, seed=9)]
    second = [g.digest() for _, g in sample_circulant_graphs(43, trials=4, seed=9)]
    assert first == second
    a = [g.digest() for g in sample_bicirculant_22_22(trials=3, seed=4)]
    b = [g.digest() for g in sample_bicirculant_22_22(trials=3, seed=4)]
    assert a == b
