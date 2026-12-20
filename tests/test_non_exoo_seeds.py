from rre.non_exoo_seeds import degree_regular_k43_seeds


def test_non_exoo_regular_k43_seeds_are_deterministic_and_degree_admissible():
    first = degree_regular_k43_seeds(20261220)
    second = degree_regular_k43_seeds(20261220)
    assert [name for name, _ in first] == [
        "random-regular-d18", "random-regular-d20",
        "random-regular-d22", "random-regular-d24",
    ]
    assert [graph.digest() for _, graph in first] == [
        graph.digest() for _, graph in second
    ]
    for _, graph in first:
        assert graph.n == 43
        degrees = [graph.adjacency[v].bit_count() for v in range(43)]
        assert len(set(degrees)) == 1
        assert 18 <= degrees[0] <= 24
