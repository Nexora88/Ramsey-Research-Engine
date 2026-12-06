from __future__ import annotations

import itertools

import pytest

from rre.ai_guided_sat import critical_edge_scores, enumerate_cubes, rank_k43_split_variables
from rre.graph import Graph


def test_cube_partition_is_exhaustive_and_disjoint():
    variables = [(0, 1), (0, 2), (1, 2)]
    cubes = enumerate_cubes(variables, 3)
    assert len(cubes) == 8
    assert len(set(cubes)) == 8
    assert set(cubes) == set(itertools.product((False, True), repeat=3))


def test_cube_depth_zero_is_one_empty_cube():
    assert enumerate_cubes([(0, 1)], 0) == [()]


def test_cube_enumerator_rejects_duplicate_split_variables():
    with pytest.raises(ValueError, match="unique"):
        enumerate_cubes([(0, 1), (0, 1)], 2)


def test_critical_edge_score_detects_single_minority_edge():
    # On K5, a colouring with nine red edges has exactly one critical blue edge.
    edges = [(u, v) for u in range(5) for v in range(u + 1, 5) if (u, v) != (0, 1)]
    scores = critical_edge_scores(Graph.from_edges(5, edges))
    assert scores == {(0, 1): 1}


def test_k43_ranker_returns_all_903_variables_with_stable_ties():
    core = Graph.from_edges(42, [])
    ranked = rank_k43_split_variables(core)
    assert len(ranked) == 903
    assert len(set(ranked)) == 903
    assert ranked == sorted(ranked)
