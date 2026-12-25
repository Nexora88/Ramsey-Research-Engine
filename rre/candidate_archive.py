"""Durable, independently checked archive for generated Ramsey graph candidates.

This module is deliberately a candidate/evidence transport layer. It does not
claim search completeness and never promotes a solver status into a theorem.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

from .graph import Graph
from .graph6 import encode_graph6_extended
from .verify import verify_graph

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class CandidateRejected(ValueError):
    """Raised when required candidate provenance is malformed."""


class CandidateArchive:
    """Append-only candidate archive with content-addressed graph files.

    A candidate is rechecked by RRE's exact red/complement K5 verifier before
    it is accepted into the archive. Each record includes source provenance,
    graph hashes, graph6 bytes, and the independent verification result.
    Existing records are idempotent by graph SHA-256.
    """

    SCHEMA_VERSION = 1

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.graph_dir = self.directory / "graphs"
        self.graph_dir.mkdir(parents=True, exist_ok=True)
        self.records_path = self.directory / "candidates.jsonl"
        self.manifest_path = self.directory / "SHA256SUMS.txt"

    @staticmethod
    def _required_text(value: str, field: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise CandidateRejected(f"{field} must be a non-empty string")
        return value.strip()

    @staticmethod
    def _read_existing_hashes(path: Path) -> set[str]:
        hashes: set[str] = set()
        if not path.exists():
            return hashes
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                record = json.loads(line)
                digest = record.get("graph_sha256")
                if isinstance(digest, str):
                    hashes.add(digest)
        return hashes

    def archive_candidate(
        self,
        graph: Graph,
        *,
        source: str,
        generator: str,
        source_revision: str | None = None,
        run_id: str | None = None,
        parameters: dict[str, Any] | None = None,
        target_order: int = 43,
    ) -> dict[str, Any]:
        """Verify and archive one candidate; never infer search completeness."""
        source = self._required_text(source, "source")
        generator = self._required_text(generator, "generator")
        if type(target_order) is not int or target_order < 1:
            raise CandidateRejected("target_order must be a positive integer")
        if source_revision is not None:
            source_revision = self._required_text(source_revision, "source_revision")
        if run_id is not None:
            run_id = self._required_text(run_id, "run_id")
        if parameters is not None and not isinstance(parameters, dict):
            raise CandidateRejected("parameters must be a JSON object")

        graph_bytes = encode_graph6_extended(graph) + b"\n"
        graph_sha = graph.digest()
        graph_file = self.graph_dir / f"{graph_sha}.g6"
        if graph_file.exists():
            if graph_file.read_bytes() != graph_bytes:
                raise RuntimeError("content-addressed graph path contains different bytes")
        else:
            temporary = graph_file.with_suffix(".g6.tmp")
            temporary.write_bytes(graph_bytes)
            os.replace(temporary, graph_file)

        verification = verify_graph(graph)
        k5_free = verification["valid"] is True
        if graph.n == target_order and k5_free:
            classification = "verified_target_order_witness"
        elif k5_free:
            classification = "verified_k5_free_candidate"
        else:
            classification = "rejected_monochromatic_k5"

        record: dict[str, Any] = {
            "schema_version": self.SCHEMA_VERSION,
            "graph_sha256": graph_sha,
            "graph6_file": f"graphs/{graph_sha}.g6",
            "graph6_sha256": hashlib.sha256(graph_bytes).hexdigest(),
            "order": graph.n,
            "edge_count": graph.edge_count,
            "target_order": target_order,
            "classification": classification,
            "source": source,
            "generator": generator,
            "source_revision": source_revision,
            "run_id": run_id,
            "parameters": parameters or {},
            "verification": verification,
            "scope": (
                "Candidate-level verification only. This record does not establish "
                "that the generator searched all possible colourings or branches."
            ),
        }

        existing = self._read_existing_hashes(self.records_path)
        if graph_sha not in existing:
            encoded = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
            with self.records_path.open("a", encoding="utf-8") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
        else:
            record["already_archived"] = True

        self.write_checksums()
        return record

    def write_checksums(self) -> dict[str, str]:
        """Write a deterministic SHA-256 manifest for all archive payload files."""
        checksums: dict[str, str] = {}
        for path in sorted(self.directory.rglob("*")):
            if not path.is_file() or path == self.manifest_path:
                continue
            relative = path.relative_to(self.directory).as_posix()
            checksums[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        body = "".join(f"{digest}  {name}\n" for name, digest in sorted(checksums.items()))
        temporary = self.manifest_path.with_suffix(".txt.tmp")
        temporary.write_text(body, encoding="utf-8")
        os.replace(temporary, self.manifest_path)
        return checksums

    def verify_archive(self) -> dict[str, Any]:
        """Recheck every archived graph and every checksum without trusting labels."""
        if not self.records_path.exists():
            return {"valid": True, "records": 0, "errors": []}
        errors: list[str] = []
        seen: set[str] = set()
        count = 0
        with self.records_path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    continue
                count += 1
                try:
                    record = json.loads(line)
                    digest = record["graph_sha256"]
                    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
                        raise ValueError("invalid graph_sha256")
                    if digest in seen:
                        raise ValueError("duplicate graph record")
                    seen.add(digest)
                    graph_path = self.directory / record["graph6_file"]
                    graph_bytes = graph_path.read_bytes()
                    if hashlib.sha256(graph_bytes).hexdigest() != record["graph6_sha256"]:
                        raise ValueError("graph6 SHA-256 mismatch")
                    from .graph6 import decode_graph6_extended
                    graph = decode_graph6_extended(graph_bytes.strip())
                    if graph.digest() != digest:
                        raise ValueError("decoded graph SHA-256 mismatch")
                    checked = verify_graph(graph)
                    expected = (
                        "verified_target_order_witness"
                        if graph.n == record["target_order"] and checked["valid"]
                        else "verified_k5_free_candidate"
                        if checked["valid"]
                        else "rejected_monochromatic_k5"
                    )
                    if record["classification"] != expected:
                        raise ValueError("classification does not match independent verification")
                    if record["verification"].get("graph_sha256") != digest:
                        raise ValueError("record verification hash mismatch")
                except (AttributeError, IndexError, KeyError, OSError, TypeError, ValueError) as exc:
                    errors.append(f"line {line_number}: {exc}")

        expected_checksums: dict[str, str] = {}
        for path in sorted(self.directory.rglob("*")):
            if not path.is_file() or path == self.manifest_path:
                continue
            relative = path.relative_to(self.directory).as_posix()
            expected_checksums[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        recorded_checksums: dict[str, str] = {}
        if self.manifest_path.exists():
            for line in self.manifest_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                digest, separator, relative = line.partition("  ")
                if not separator or not _SHA256.fullmatch(digest):
                    errors.append("malformed SHA256SUMS.txt entry")
                    continue
                recorded_checksums[relative] = digest
        else:
            errors.append("SHA256SUMS.txt is missing")
        if recorded_checksums != expected_checksums:
            errors.append("SHA256SUMS.txt does not match archive payloads")
        return {"valid": not errors, "records": count, "errors": errors}
