from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    edge_flip_delta_k5_native,
    find_monochromatic_k5,
    native_available,
)
from rre.verify import find_monochromatic_k5 as python_find


def test_native_backend_status_is_boolean():
    assert isinstance(native_available(), bool)


def test_native_matches_python_reference_when_available():
    if not native_available():
        return
    cases = [
        Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)]),
        Graph.from_edges(5, []),
        Graph.from_edges(5, [(i, (i + 1) % 5) for i in range(5)]),
        Graph.from_edges(10, [(u, v) for u in range(10) for v in range(u + 1, 10)
                              if (u * 11 + v * 7) % 4 == 0]),
    ]
    for graph in cases:
        expected = python_find(graph)
        actual = find_monochromatic_k5(list(graph.adjacency))
        assert actual == expected


def test_native_dfs_matches_python_search_when_available():
    if not native_available():
        return
    from rre.graph import Graph
    from rre.native import search_r55_candidate_native
    from rre.search import search_r55_candidate

    for vertices in range(5, 9):
        for symmetry in (False, True):
            expected = search_r55_candidate(
                vertices, node_limit=100_000, symmetry_breaking=symmetry,
            )
            actual = search_r55_candidate_native(
                vertices, node_limit=100_000, symmetry_breaking=symmetry,
            )
            assert actual["status"] == expected.status
            assert actual["decision_nodes"] == expected.decision_nodes
            assert actual["pruned_branches"] == expected.pruned_branches
            assert actual["symmetry_breaking"] is symmetry
            if expected.graph is None:
                assert actual["red_edges"] == []
            else:
                graph = Graph.from_edges(vertices, actual["red_edges"])
                assert graph.digest() == expected.graph.digest()


def test_native_k5_energy_and_edge_delta_match_full_recount():
    if not native_available():
        return
    import random

    rng = random.Random(20261205)
    for vertices in (5, 7, 10, 16):
        edges = [(u, v) for u in range(vertices) for v in range(u + 1, vertices)]
        red_edges = [edge for edge in edges if rng.random() < 0.5]
        before = count_monochromatic_k5_native(vertices, red_edges)
        red_set = set(red_edges)
        for u, v in edges:
            delta = edge_flip_delta_k5_native(vertices, red_edges, u, v)
            changed = set(red_set)
            if (u, v) in changed:
                changed.remove((u, v))
            else:
                changed.add((u, v))
            after = count_monochromatic_k5_native(vertices, sorted(changed))
            assert after - before == delta


def test_native_annealing_is_deterministic_and_reports_energy():
    if not native_available():
        return
    from rre.native import simulated_annealing_k5_native

    vertices = 10
    red_edges = [(u, v) for u in range(vertices) for v in range(u + 1, vertices)
                 if (u * 13 + v * 7) % 3 == 0]
    kwargs = {"iterations": 500, "seed": 19, "initial_temperature": 2.0, "cooling_rate": 0.999}
    first = simulated_annealing_k5_native(vertices, red_edges, **kwargs)
    second = simulated_annealing_k5_native(vertices, red_edges, **kwargs)
    # The verifier reports wall-clock timing, which is intentionally nondeterministic.
    # Compare the deterministic search result and all verification fields except timing.
    for key in (
        "status", "initial_energy", "best_energy", "iterations_run",
        "best_red_edges", "witness_verified",
    ):
        assert first.get(key) == second.get(key)
    if "verification" in first or "verification" in second:
        first_verification = {
            key: value for key, value in first["verification"].items()
            if key != "verification_seconds"
        }
        second_verification = {
            key: value for key, value in second["verification"].items()
            if key != "verification_seconds"
        }
        assert first_verification == second_verification
    assert first["best_energy"] <= first["initial_energy"]
    assert first["best_energy"] == count_monochromatic_k5_native(
        vertices, first["best_red_edges"],
    )


def _python_monochromatic_k5_count(vertices, red_edges):
    from itertools import combinations

    red = set(red_edges)
    total = 0
    for vertices5 in combinations(range(vertices), 5):
        edges5 = list(combinations(vertices5, 2))
        if all(edge in red for edge in edges5) or all(edge not in red for edge in edges5):
            total += 1
    return total


def test_native_k5_energy_matches_independent_python_enumerator():
    if not native_available():
        return
    import random

    rng = random.Random(5543)
    for vertices in (5, 7, 10, 16):
        edges = [(u, v) for u in range(vertices) for v in range(u + 1, vertices)]
        red_edges = [edge for edge in edges if rng.random() < 0.5]
        assert count_monochromatic_k5_native(vertices, red_edges) == (
            _python_monochromatic_k5_count(vertices, red_edges)
        )


def test_zero_energy_local_search_candidate_is_independently_verified():
    if not native_available():
        return
    from rre.native import simulated_annealing_k5_native

    result = simulated_annealing_k5_native(4, [], iterations=0, seed=7)
    assert result["status"] == "witness_found"
    assert result["best_energy"] == 0
    assert result["witness_verified"] is True
    assert result["verification"]["valid"] is True
