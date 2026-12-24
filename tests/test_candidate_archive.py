from __future__ import annotations

import json

from rre.candidate_archive import CandidateArchive
from rre.graph import Graph


def test_archives_and_rechecks_k5_free_target_witness(tmp_path) -> None:
    graph = Graph.from_edges(5, [])
    archive = CandidateArchive(tmp_path / "archive")
    record = archive.archive_candidate(
        graph,
        source="unit-test",
        generator="test-generator",
        target_order=5,
        parameters={"seed": 7},
    )
    assert record["classification"] == "verified_target_order_witness"
    assert archive.verify_archive()["valid"] is True
    stored = json.loads((tmp_path / "archive" / "candidates.jsonl").read_text().splitlines()[0])
    assert stored["graph_sha256"] == graph.digest()


def test_archive_is_idempotent_by_graph_hash(tmp_path) -> None:
    graph = Graph.from_edges(6, [(0, 1), (2, 3)])
    archive = CandidateArchive(tmp_path / "archive")
    first = archive.archive_candidate(graph, source="seed", generator="g")
    second = archive.archive_candidate(graph, source="seed", generator="g")
    assert first["graph_sha256"] == second["graph_sha256"]
    assert second["already_archived"] is True
    assert len((tmp_path / "archive" / "candidates.jsonl").read_text().splitlines()) == 1


def test_monochromatic_k5_is_archived_as_rejected(tmp_path) -> None:
    graph = Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)])
    archive = CandidateArchive(tmp_path / "archive")
    record = archive.archive_candidate(graph, source="test", generator="complete")
    assert record["classification"] == "rejected_monochromatic_k5"
    assert archive.verify_archive()["valid"] is True


def test_archive_detects_tampered_graph_file(tmp_path) -> None:
    graph = Graph.from_edges(5, [])
    archive = CandidateArchive(tmp_path / "archive")
    record = archive.archive_candidate(graph, source="test", generator="empty")
    graph_path = tmp_path / "archive" / record["graph6_file"]
    graph_path.write_bytes(b"tampered\n")
    result = archive.verify_archive()
    assert result["valid"] is False
    assert any("SHA-256 mismatch" in error for error in result["errors"])
