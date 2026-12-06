from __future__ import annotations

from pathlib import Path

import pytest

from rre.catalog_audit import (
    audit_catalog_bytes,
    complement_graph,
    encode_graph6,
    independent_verify,
)
from rre.graph import Graph
from rre.graph6 import decode_graph6


def test_complement_is_involution_and_encoding_round_trips():
    graph = Graph.from_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4)])
    assert complement_graph(complement_graph(graph)) == graph
    assert decode_graph6(encode_graph6(graph)) == graph


def test_independent_verifier_detects_both_monochromatic_colors():
    red = Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)])
    blue = Graph.from_edges(5, [])
    assert independent_verify(red) == {"valid": False, "red_k5": True, "blue_k5": False}
    assert independent_verify(blue) == {"valid": False, "red_k5": False, "blue_k5": True}


def test_audit_one_source_record_produces_two_orientations():
    source = Path("data/mckay_r55_42some.graph6").read_bytes()
    first = source.splitlines()[0] + b"\n"
    result = audit_catalog_bytes(first, expected_records=1)
    assert result["source_record_count"] == 1
    assert result["oriented_record_count"] == 2
    assert [row["orientation"] for row in result["rows"]] == ["source", "complement"]
    assert all(row["independent_verifier"] == "PASS" for row in result["rows"])
    assert all(row["rre_verifier"] == "PASS" for row in result["rows"])
    assert len(result["inventory_bytes"].splitlines()) == 3


def test_audit_rejects_wrong_source_count():
    source = Path("data/mckay_r55_42some.graph6").read_bytes()
    with pytest.raises(ValueError, match="expected 327 records"):
        audit_catalog_bytes(source, expected_records=327)
