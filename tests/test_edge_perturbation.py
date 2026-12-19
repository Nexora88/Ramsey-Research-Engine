from itertools import combinations, product

import pytest

from rre.edge_perturbation import (
    apply_edge_flips,
    build_edge_flip_cnf,
    edge_flip_candidate_pool,
)
from rre.graph import Graph
from rre.verify import verify_graph


def _cnf_satisfied(clauses: list[list[int]], assignment: dict[int, bool]) -> bool:
    return all(
        any(assignment[abs(literal)] == (literal > 0) for literal in clause)
        for clause in clauses
    )


def test_k5_flip_cnf_matches_independent_verifier_for_every_assignment():
    seed = Graph.from_edges(5, list(combinations(range(5), 2)))
    pool = edge_flip_candidate_pool(seed)
    assert len(pool) == 10
    clauses, metadata, ordered_pool = build_edge_flip_cnf(seed, pool)
    assert metadata["candidate_pool_covers_seed_violations"] is True
    assert metadata["empty_clause_count"] == 0
    for bits in product((False, True), repeat=len(ordered_pool)):
        assignment = {index + 1: value for index, value in enumerate(bits)}
        flipped = [edge for index, edge in enumerate(ordered_pool, 1) if assignment[index]]
        graph = apply_edge_flips(seed, flipped)
        assert _cnf_satisfied(clauses, assignment) == verify_graph(graph)["valid"]


def test_seed_violation_pool_covers_all_existing_monochromatic_k5s():
    seed = Graph.from_edges(5, [])
    pool = edge_flip_candidate_pool(seed)
    clauses, metadata, _ = build_edge_flip_cnf(seed, pool)
    assert len(pool) == 10
    assert metadata["seed_blue_k5_count"] == 1
    assert metadata["candidate_pool_covers_seed_violations"] is True
    assert metadata["empty_clause_count"] == 0
    assert all(clauses)


def test_empty_candidate_pool_exposes_unrepairable_fixed_k5():
    seed = Graph.from_edges(5, list(combinations(range(5), 2)))
    clauses, metadata, _ = build_edge_flip_cnf(seed, [])
    assert metadata["empty_clause_count"] == 1
    assert [] in clauses


def test_candidate_edges_are_normalised_and_validated():
    seed = Graph.from_edges(5, [])
    assert (0, 4) in edge_flip_candidate_pool(seed, [(4, 0)])
    with pytest.raises(ValueError):
        edge_flip_candidate_pool(seed, [(1, 1)])
    with pytest.raises(ValueError):
        edge_flip_candidate_pool(seed, [(0, 5)])


def test_empty_solver_proof_uses_explicit_checker_gated_rup_fallback():
    from scripts.run_ge_example62_perturbation import proof_payload

    payload, source = proof_payload(None)
    assert payload == "0\n"
    assert source == "empty_clause_rup_fallback"

    payload, source = proof_payload([])
    assert payload == "0\n"
    assert source == "empty_clause_rup_fallback"

    payload, source = proof_payload(["1 -2 0", "0"])
    assert payload == "1 -2 0\n0\n"
    assert source == "glucose4_exported_drup"


def test_near_monochromatic_k5e_buffer_is_deterministic_and_overlap_scoped():
    from rre.edge_perturbation import near_monochromatic_k5e_buffer_edges

    all_edges = list(combinations(range(6), 2))
    seed = Graph.from_edges(6, [edge for edge in all_edges if edge != (4, 5)])
    violations = [("red", (0, 1, 2, 3, 4))]
    edges, metadata = near_monochromatic_k5e_buffer_edges(seed, violations)
    # The qualifying 5-set is (0, 1, 2, 3, 5); all ten of its edges
    # are red, and the unrelated edge (4, 5) is not part of that set.
    expected_group_edges = list(combinations((0, 1, 2, 3, 5), 2))
    assert edges == expected_group_edges
    assert metadata["qualifying_five_sets"] == 1
    assert metadata["buffer_edge_count"] == 10
    assert metadata["selection_is_heuristic_not_a_constraint"] is True


def test_near_monochromatic_k5e_buffer_rejects_invalid_threshold():
    from rre.edge_perturbation import near_monochromatic_k5e_buffer_edges

    with pytest.raises(ValueError):
        near_monochromatic_k5e_buffer_edges(Graph.from_edges(5, []), monochromatic_edges=11)
