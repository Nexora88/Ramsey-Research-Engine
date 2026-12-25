from __future__ import annotations

import json
import sqlite3

from scripts.archive_inside_out_candidates import import_frontier
from rre.candidate_archive import CandidateArchive
from rre.graph import Graph
from rre.graph6 import encode_graph6_extended


def test_archives_and_rechecks_k5_free_target_witness(tmp_path) -> None:
    graph = Graph.from_edges(5, [(0, 1)])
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
    graph = Graph.from_edges(5, [(0, 1)])
    archive = CandidateArchive(tmp_path / "archive")
    record = archive.archive_candidate(graph, source="test", generator="empty")
    graph_path = tmp_path / "archive" / record["graph6_file"]
    graph_path.write_bytes(b"tampered\n")
    result = archive.verify_archive()
    assert result["valid"] is False
    assert any("SHA-256 mismatch" in error for error in result["errors"])

def test_importer_reads_frontier_without_mutating_source_database(tmp_path) -> None:
    graph = Graph.from_edges(5, [(0, 1)])
    database = tmp_path / "frontier.sqlite"
    connection = sqlite3.connect(database)
    connection.execute(
        """CREATE TABLE states (
            canonical_graph6 TEXT PRIMARY KEY,
            graph_order INTEGER NOT NULL,
            layer INTEGER NOT NULL,
            canonical_sha256 TEXT NOT NULL,
            representative_sha256 TEXT NOT NULL,
            source_graph_sha256 TEXT NOT NULL,
            extension_mask TEXT,
            colour_orientation TEXT NOT NULL
        )"""
    )
    connection.execute(
        "INSERT INTO states VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            encode_graph6_extended(graph).decode("ascii"),
            graph.n,
            graph.n,
            "0" * 64,
            graph.digest(),
            "1" * 64,
            None,
            "identity",
        ),
    )
    connection.commit()
    connection.close()

    report = import_frontier(database, tmp_path / "handoff", run_id="test-run")
    assert report["records_read"] == 1
    assert report["verified_k5_free_candidate"] == 1
    assert report["archive_verification"]["valid"] is True

    reopened = sqlite3.connect(f"file:{database.resolve()}?mode=ro", uri=True)
    try:
        assert reopened.execute("SELECT COUNT(*) FROM states").fetchone()[0] == 1
    finally:
        reopened.close()
