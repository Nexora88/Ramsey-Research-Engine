from itertools import combinations, product

import pytest

from rre.graph import Graph
from rre.two_block_circulant import (
    build_two_block_circulant_cnf,
    canonical_rotation_orbit,
    two_block_circulant_graph,
    two_block_orbit_variable,
)
from rre.verify import verify_graph


def _cnf_satisfied(clauses: list[list[int]], assignment: dict[int, bool]) -> bool:
    return all(
        any(assignment[abs(literal)] == (literal > 0) for literal in clause)
        for clause in clauses
    )


def test_two_block_orbit_mapping_is_rotation_invariant():
    m = 5
    for u, v in combinations(range(2 * m), 2):
        original = two_block_orbit_variable(m, u, v)
        for shift in range(m):
            rotated_u = (u // m) * m + ((u % m + shift) % m)
            rotated_v = (v // m) * m + ((v % m + shift) % m)
            assert two_block_orbit_variable(m, rotated_u, rotated_v) == original


def test_canonical_rotation_orbit_is_stable():
    m = 4
    group = (0, 2, 5, 6, 7)
    canonical = canonical_rotation_orbit(group, m)
    assert all(
        canonical_rotation_orbit(
            tuple(sorted((v // m) * m + ((v % m + shift) % m) for v in group)), m
        ) == canonical
        for shift in range(m)
    )


def test_small_exact_cnf_matches_independent_graph_verifier():
    # m=3 gives six vertices and four orbit variables: exhaust all 16 colourings.
    clauses, metadata = build_two_block_circulant_cnf(3, color_swap_breaking=False)
    assert metadata["orbit_variables"] == 4
    for bits in product((False, True), repeat=metadata["orbit_variables"]):
        assignment = {index + 1: value for index, value in enumerate(bits)}
        graph = two_block_circulant_graph(3, assignment)
        assert _cnf_satisfied(clauses, assignment) == verify_graph(graph)["valid"]


def test_colour_swap_breaking_keeps_one_orientation():
    clauses, metadata = build_two_block_circulant_cnf(3, color_swap_breaking=True)
    assert metadata["color_swap_breaking"] is True
    assert [-1] in clauses
    unrestricted, _ = build_two_block_circulant_cnf(3, color_swap_breaking=False)
    # Every unrestricted satisfying assignment has a complementary assignment
    # with variable 1 false; the symmetry breaker does not remove all witnesses.
    assert len(clauses) == len(unrestricted) + 1


def test_order44_encoding_is_compact_and_deterministic():
    first, meta_first = build_two_block_circulant_cnf(22)
    second, meta_second = build_two_block_circulant_cnf(22)
    assert meta_first == meta_second
    assert first == second
    assert meta_first["vertices"] == 44
    assert meta_first["orbit_variables"] == 33
    assert meta_first["five_set_rotation_orbits"] < 1_086_008
    assert len(first) == meta_first["clauses"]


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        build_two_block_circulant_cnf(2)
    with pytest.raises(ValueError):
        two_block_orbit_variable(4, 0, 8)
    with pytest.raises(ValueError):
        two_block_circulant_graph(3, {1: True})
