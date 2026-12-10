from rre.correlations import analyze_neighborhood_correlations
from rre.graph import Graph


def test_pair_neighborhood_double_counting_identities_on_small_graphs():
    for n in range(1, 7):
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        for mask in range(1 << len(pairs)):
            graph = Graph.from_edges(
                n, [edge for i, edge in enumerate(pairs) if mask & (1 << i)]
            )
            result = analyze_neighborhood_correlations(graph)
            assert result["all_correlation_identities_hold"]


def test_k43_pair_variable_inventory_has_exactly_903_pairs():
    graph = Graph.from_edges(43, [])
    result = analyze_neighborhood_correlations(graph)
    assert result["pairs"] == 903
    assert len(result["pair_variables"]) == 903
    assert result["red_edges"] + result["blue_edges"] == 903
