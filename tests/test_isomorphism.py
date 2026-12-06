"""Regression tests for nauty canonicalization and colour policies."""
from __future__ import annotations

import pytest

pynauty = pytest.importorskip("pynauty")

from rre.catalog_audit import complement_graph
from rre.graph import Graph
from rre.isomorphism import (
    canonical_record, same_isomorphism_class, verify_isomorphism_mapping,
    verify_mapping_between,
)


def relabel(graph: Graph, permutation: tuple[int, ...]) -> Graph:
    return Graph.from_edges(
        graph.n,
        ((permutation[u], permutation[v]) for u, v in graph.edges()),
    )


def test_relabelled_graphs_have_same_nauty_certificate() -> None:
    graph = Graph.from_edges(7, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 5)])
    renamed = relabel(graph, (3, 6, 1, 5, 0, 4, 2))
    assert same_isomorphism_class(graph, renamed)
    mapping = verify_mapping_between(graph, renamed)
    assert mapping is not None
    assert verify_isomorphism_mapping(graph, renamed, mapping)


def test_nonisomorphic_graphs_do_not_collapse() -> None:
    path = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    cycle = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
    assert not same_isomorphism_class(path, cycle)


def test_colour_swap_is_separate_policy() -> None:
    graph = Graph.from_edges(6, [(0, 1), (1, 2), (2, 3)])
    complement = complement_graph(graph)
    assert not same_isomorphism_class(graph, complement)
    assert same_isomorphism_class(graph, complement, allow_colour_swap=True)


def test_canonical_record_mapping_is_a_bijection() -> None:
    graph = Graph.from_edges(6, [(0, 1), (0, 2), (2, 3), (3, 4)])
    record = canonical_record(graph)
    assert sorted(record.vertex_order) == list(range(graph.n))
