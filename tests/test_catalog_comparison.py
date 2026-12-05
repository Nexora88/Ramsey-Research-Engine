from __future__ import annotations

from itertools import combinations

import pytest

nx = pytest.importorskip("networkx")

from rre.catalog import _verify_isomorphism_mapping, compare_candidate_to_catalog
from rre.graph import Graph
from rre.graph6 import decode_graph6_catalog

CATALOG = "data/mckay_r55_42some.graph6"
PROVENANCE = "data/mckay_r55_42some.yml"


def _first_catalog_graph():
    from pathlib import Path

    return decode_graph6_catalog(Path(CATALOG).read_bytes())[0]


def test_catalog_graph_matches_with_independently_checked_mapping():
    graph = _first_catalog_graph()
    result = compare_candidate_to_catalog(graph)
    assert result["status"] == "matched_known_catalog"
    assert result["total_isomorphism_matches"] >= 1
    assert result["match_sample"][0]["mapping_independently_verified"] is True
    assert result["catalog_file_sha256"]
    assert result["catalog_provenance_sha256"]


def test_vertex_permuted_catalog_graph_still_matches():
    graph = _first_catalog_graph()
    permutation = list(reversed(range(graph.n)))
    relabeled = Graph.from_edges(
        graph.n,
        (
            (permutation[u], permutation[v])
            for u, v in graph.edges()
        ),
    )
    result = compare_candidate_to_catalog(relabeled)
    assert result["status"] == "matched_known_catalog"
    assert result["match_sample"][0]["mapping_independently_verified"] is True


def test_candidate_below_catalog_order_is_not_applicable():
    graph = _first_catalog_graph()
    induced = Graph.from_edges(
        41,
        (
            (u, v)
            for u, v in combinations(range(41), 2)
            if graph.adjacency[u] & (1 << v)
        ),
    )
    result = compare_candidate_to_catalog(induced)
    assert result["status"] == "not_applicable"
    assert result["candidate_vertices"] == 41


def test_mapping_checker_rejects_non_isomorphism():
    graph = _first_catalog_graph()
    identity = {vertex: vertex for vertex in range(graph.n)}
    assert _verify_isomorphism_mapping(graph, graph, identity)
    broken = dict(identity)
    broken[0], broken[1] = broken[1], broken[0]
    assert not _verify_isomorphism_mapping(graph, graph, broken)
