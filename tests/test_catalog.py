from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from rre.catalog import compare_candidate_to_catalog
from rre.graph import Graph
from rre.graph6 import decode_graph6, decode_graph6_catalog


def _single_record_catalog(tmp_path: Path) -> tuple[Graph, Path, Path]:
    source = Path("data/mckay_r55_42some.graph6").read_bytes()
    first_record = source.splitlines()[0] + b"\n"
    catalog = tmp_path / "one.graph6"
    catalog.write_bytes(first_record)
    digest = hashlib.sha256(first_record).hexdigest()
    provenance = tmp_path / "one.yml"
    provenance.write_text(
        f"records: 1\nvertices_per_record: 42\nsha256: {digest}\n"
        "source_page: https://example.invalid/catalog\n"
        "direct_file_url: https://example.invalid/catalog.g6\n"
        "pinned_commit: 0123456789abcdef\n",
        encoding="utf-8",
    )
    return decode_graph6_catalog(first_record)[0], catalog, provenance


def _complement(graph: Graph) -> Graph:
    edges = [
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if not graph.adjacency[u] & (1 << v)
    ]
    return Graph.from_edges(graph.n, edges)


def test_exact_catalog_match_has_independently_checked_mapping(tmp_path):
    graph, catalog, provenance = _single_record_catalog(tmp_path)
    result = compare_candidate_to_catalog(
        graph, catalog_path=catalog, provenance_path=provenance
    )
    assert result["status"] == "matched_known_catalog"
    assert result["catalog_records"] == 1
    assert result["total_isomorphism_matches"] >= 1
    assert result["match_sample"][0]["mapping_independently_verified"] is True
    assert result["exact_isomorphism_tests"] >= 1


def test_complement_orientation_is_matched(tmp_path):
    graph, catalog, provenance = _single_record_catalog(tmp_path)
    result = compare_candidate_to_catalog(
        _complement(graph), catalog_path=catalog, provenance_path=provenance
    )
    assert result["status"] == "matched_known_catalog"
    assert any(
        match["catalog_orientation"] == "complement"
        for match in result["match_sample"]
    )


def test_catalog_hash_mismatch_is_rejected(tmp_path):
    graph, catalog, provenance = _single_record_catalog(tmp_path)
    provenance.write_text(
        "records: 1\nvertices_per_record: 42\nsha256: " + "0" * 64 + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="hash does not match"):
        compare_candidate_to_catalog(
            graph, catalog_path=catalog, provenance_path=provenance
        )


def test_non_ramsey_candidate_is_rejected(tmp_path):
    complete_k5 = Graph.from_edges(
        5, [(u, v) for u in range(5) for v in range(u + 1, 5)]
    )
    with pytest.raises(ValueError, match="not a valid"):
        compare_candidate_to_catalog(complete_k5)


def test_candidate_below_catalog_order_is_not_applicable():
    from rre.catalog import CATALOG_ORDER

    source = Path("data/exoo_r55_lower_43.graph6").read_bytes().strip()
    witness = decode_graph6(source)
    graph = Graph.from_edges(
        CATALOG_ORDER - 1,
        [(u, v) for u, v in witness.edges() if v < CATALOG_ORDER - 1],
    )
    result = compare_candidate_to_catalog(graph)
    assert result["status"] == "not_applicable"
