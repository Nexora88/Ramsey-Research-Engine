"""Append-only, content-addressed JSONL ledger for reproducible experiments."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

TERMINAL_STATUSES = {"SAT_VALIDATED", "UNSAT_PROOF_VERIFIED", "EXHAUSTIVE"}


def experiment_id(*, source_graph_sha256: str, canonical_graph_sha256: str,
                  formula_sha256: str, movable_edges: list[list[int]], solver: str,
                  solver_version: str, budget: dict[str, Any]) -> str:
    payload = {
        "schema_version": 1,
        "source_graph_sha256": source_graph_sha256,
        "canonical_graph_sha256": canonical_graph_sha256,
        "formula_sha256": formula_sha256,
        "movable_edges": sorted(sorted(edge) for edge in movable_edges),
        "solver": solver,
        "solver_version": solver_version,
        "budget": budget,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ExperimentLedger:
    """A JSONL ledger; UNKNOWN runs never suppress reruns."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        result = []
        for line_number, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"corrupt ledger JSON at line {line_number}") from exc
            if not isinstance(item, dict) or "experiment_id" not in item or "status" not in item:
                raise ValueError(f"invalid ledger record at line {line_number}")
            result.append(item)
        return result

    def is_complete(self, identity: str) -> bool:
        return any(row["experiment_id"] == identity and row["status"] in TERMINAL_STATUSES
                   for row in self.records())

    def append(self, record: dict[str, Any]) -> None:
        if not isinstance(record.get("experiment_id"), str) or not isinstance(record.get("status"), str):
            raise ValueError("record requires string experiment_id and status")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
