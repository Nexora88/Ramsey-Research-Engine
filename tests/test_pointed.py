import pytest

from rre.graph import Graph
from rre.pointed import (
    audit_pointed_catalog_coverage,
    pointed_neighborhood_records,
    summarize_pointed_classes,
)


def test_every_vertex_has_red_and_blue_pointed_neighborhood_records():
    graph = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3)])
    records = pointed_neighborhood_records(graph)
    assert len(records) == 2 * graph.n
    assert {(row["root"], row["color"]) for row in records} == {
        (v, color) for v in range(5) for color in ("red", "blue")
    }


def test_pointed_signature_is_stable_and_summary_counts_all_roots():
    graph = Graph.from_edges(8, [(0, 1), (1, 2), (2, 3), (3, 4)])
    first = summarize_pointed_classes(graph)
    second = summarize_pointed_classes(graph)
    assert first == second
    assert first["pointed_records"] == 16
    assert sum(item["multiplicity"] for item in first["classes"]) == 16


def test_catalog_coverage_is_explicit_and_relative_to_expected_universe():
    a, b = "a" * 64, "b" * 64
    complete = audit_pointed_catalog_coverage([a, b], [a, b])
    assert complete["coverage_complete_relative_to_declared_universe"]
    missing = audit_pointed_catalog_coverage([a, b], [a])
    assert not missing["coverage_complete_relative_to_declared_universe"]
    duplicate = audit_pointed_catalog_coverage([a, b], [a, b, b])
    assert duplicate["duplicate_observations"] == [b]
    assert not duplicate["coverage_complete_relative_to_declared_universe"]


def test_catalog_rejects_non_sha256_signatures():
    with pytest.raises(ValueError):
        audit_pointed_catalog_coverage(["bad"], ["bad"])
