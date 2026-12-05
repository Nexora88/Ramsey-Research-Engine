from rre.search import BLUE, RED, canonicalize_coloring, search_r55_candidate
from rre.verify import verify_graph


def test_search_returns_a_valid_candidate_for_small_order():
    result = search_r55_candidate(6)
    assert result.status == "found"
    assert result.graph is not None
    assert verify_graph(result.graph)["valid"] is True


def test_color_swap_symmetry_break_keeps_a_candidate():
    reduced = search_r55_candidate(5, symmetry_breaking=True)
    full = search_r55_candidate(5, symmetry_breaking=False)
    assert reduced.status == "found"
    assert full.status == "found"
    assert reduced.graph is not None
    assert full.graph is not None
    assert verify_graph(reduced.graph)["valid"] is True
    assert verify_graph(full.graph)["valid"] is True


def test_node_limit_is_reported_as_inconclusive():
    result = search_r55_candidate(8, node_limit=1)
    assert result.status == "budget_exhausted"
    assert result.graph is None
    assert result.decision_nodes == 1


def test_invalid_search_parameters_are_rejected():
    import pytest

    with pytest.raises(ValueError):
        search_r55_candidate(-1)
    with pytest.raises(ValueError):
        search_r55_candidate(5, node_limit=0)
    with pytest.raises(TypeError):
        search_r55_candidate(5, symmetry_breaking=1)

def test_incremental_k5_pruning_matches_all_colorings_of_k5():
    from itertools import combinations

    from rre.search import BLUE, RED, _completes_monochromatic_k5

    pairs = list(combinations(range(5), 2))
    for mask in range(1 << len(pairs)):
        colors = [RED if mask & (1 << index) else BLUE
                  for index in range(len(pairs))]
        for color in (RED, BLUE):
            if colors[-1] != color:
                continue
            rows = [0] * 5
            for (u, v), edge_color in zip(pairs, colors, strict=True):
                if edge_color == color:
                    rows[u] |= 1 << v
                    rows[v] |= 1 << u
            assert _completes_monochromatic_k5(rows, 3, 4) is all(
                edge_color == color for edge_color in colors
            )


def test_stronger_symmetry_break_preserves_search_feasibility():
    reduced = search_r55_candidate(6, symmetry_breaking=True)
    unrestricted = search_r55_candidate(6, symmetry_breaking=False)
    assert reduced.status == unrestricted.status == "found"
    assert reduced.graph is not None and unrestricted.graph is not None
    assert verify_graph(reduced.graph)["valid"] is True
    assert verify_graph(unrestricted.graph)["valid"] is True


def test_canonicalization_covers_every_k5_coloring_orbit():
    from itertools import combinations

    pairs = list(combinations(range(5), 2))
    for mask in range(1 << len(pairs)):
        colors = tuple(RED if mask & (1 << i) else BLUE for i in range(len(pairs)))
        canonical = canonicalize_coloring(5, colors)
        again = canonicalize_coloring(5, canonical)
        assert canonical == again
        root_row = canonical[:4]
        assert root_row == tuple(sorted(root_row))
        assert root_row.count(RED) >= 2


def test_root_row_normalization_survives_color_swap_and_root_permutation():
    from itertools import combinations

    vertices = 6
    pairs = list(combinations(range(vertices), 2))
    colors = tuple(RED if (i * 7 + i // 3) % 2 else BLUE for i in range(len(pairs)))
    original = canonicalize_coloring(vertices, colors)
    swapped = canonicalize_coloring(vertices, tuple(1 - c for c in colors))
    permutation = [0, 3, 1, 5, 2, 4]
    color_map = {edge: color for edge, color in zip(pairs, colors, strict=True)}
    relabeled = tuple(
        color_map[tuple(sorted((permutation[u], permutation[v])))]
        for u, v in pairs
    )
    relabeled_normalized = canonicalize_coloring(vertices, relabeled)
    assert original == swapped
    assert relabeled_normalized[:vertices - 1] == tuple(
        sorted(relabeled_normalized[:vertices - 1])
    )
    assert relabeled_normalized[:vertices - 1].count(RED) >= (vertices - 1 + 1) // 2
