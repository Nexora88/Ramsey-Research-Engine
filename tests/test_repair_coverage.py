from itertools import combinations, product

import pytest

from rre.graph import Graph
from rre.repair_coverage import (
    RepairRegion,
    build_uncovered_k5_free_cnf,
    edge_variable_map,
    is_k5_free,
    graph_from_model,
    is_k5_free,
    region_exclusion_clause,
)


def test_region_is_exact_fixed_edge_subcube():
    source = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3)])
    region = RepairRegion(source, (0,))
    assert len(region.fixed_edges) == 6
    assert region.contains(source)
    changed_inside = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (0, 4)])
    assert region.contains(changed_inside)
    changed_outside = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (1, 3)])
    assert not region.contains(changed_outside)


def test_exclusion_clause_is_false_inside_and_true_outside():
    source = Graph.from_edges(5, [(0, 1), (1, 2)])
    region = RepairRegion(source, (0,))
    clause = region_exclusion_clause(region, edge_variable_map(5))
    inside_model = {
        variable if (u, v) in set(map(tuple, source.edges())) else -variable
        for (u, v), variable in edge_variable_map(5).items()
    }
    assert not any(lit in inside_model for lit in clause)
    edge = region.fixed_edges[0]
    changed_edges = set(map(tuple, source.edges()))
    changed_edges.symmetric_difference_update({edge})
    outside_model = {
        variable if (u, v) in changed_edges else -variable
        for (u, v), variable in edge_variable_map(5).items()
    }
    assert region_exclusion_clause(region, edge_variable_map(5))
    assert any(lit in outside_model for lit in clause)


def test_model_round_trip_and_k5_free_checker():
    graph = Graph.from_edges(5, [(0, 1), (0, 2), (1, 2)])
    mapping = edge_variable_map(5)
    model = [
        variable if graph.adjacency[u] & (1 << v) else -variable
        for (u, v), variable in mapping.items()
    ]
    assert graph_from_model(5, model) == graph
    assert not is_k5_free(Graph.from_edges(5, combinations(range(5), 2)))


def test_coverage_formula_contains_one_exclusion_clause_per_region():
    source = Graph.from_edges(5, [(0, 1), (1, 2)])
    regions = [RepairRegion(source, (0,)), RepairRegion(source, (1,))]
    cnf = build_uncovered_k5_free_cnf(5, regions)
    assert len(cnf.clauses) == 2 * 1 + 2
    assert all(clause for clause in cnf.clauses)


def test_rejects_mismatched_orders():
    region = RepairRegion(Graph.from_edges(5, []), (0,))
    with pytest.raises(ValueError):
        build_uncovered_k5_free_cnf(6, [region])

def test_coverage_cnf_matches_bruteforce_on_all_order_five_colourings():
    source_a = Graph.from_edges(5, [(0, 1), (0, 2), (1, 2), (3, 4)])
    source_b = Graph.from_edges(5, [(0, 3), (1, 3), (2, 4), (3, 4)])
    regions = [RepairRegion(source_a, (0, 1)), RepairRegion(source_b, (2, 4))]
    mapping = edge_variable_map(5)
    cnf = build_uncovered_k5_free_cnf(5, regions)

    for bits in product((False, True), repeat=len(mapping)):
        edges = [edge for edge, bit in zip(mapping, bits, strict=True) if bit]
        graph = Graph.from_edges(5, edges)
        assignment = {variable: bit for variable, bit in zip(mapping.values(), bits, strict=True)}
        formula_satisfied = all(
            any(assignment[abs(literal)] == (literal > 0) for literal in clause)
            for clause in cnf.clauses
        )
        expected = is_k5_free(graph) and not any(region.contains(graph) for region in regions)
        assert formula_satisfied == expected
