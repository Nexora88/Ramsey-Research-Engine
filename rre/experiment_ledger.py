"""Append-only ledger keyed by canonical graph and canonical movable edges."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

# An enumerated frontier is complete only after its final UNSAT proof is checked.
TERMINAL_STATUSES = {
    "SAT_WITNESS_VALIDATED",
    "UNSAT_PROOF_VERIFIED",
    "MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED",
}


def experiment_id(
    *,
    canonical_graph_sha256: str,
    canonical_order: int,
    formula_sha256: str,
    canonical_movable_edges: list[list[int]],
    solver: str,
    solver_version: str,
    budget: dict[str, Any],
    task_kind: str = "enumerate_all_models",
    canonicalization_policy: str = "swap",
    source_graph_sha256: str | None = None,
) -> str:
    """Hash canonical coordinates, never raw labels, into experiment identity.

    source_graph_sha256 is accepted for provenance at the call site but is
    intentionally excluded from the key: isomorphic inputs must share an ID.
    The caller must obtain canonical_movable_edges from canonicalize_edge_set.
    """
    if type(canonical_order) is not int or canonical_order < 1:
        raise ValueError("canonical_order must be a positive integer")
    if not isinstance(canonical_graph_sha256, str) or len(canonical_graph_sha256) != 64:
        raise ValueError("canonical_graph_sha256 must be a SHA-256 hex digest")
    if not isinstance(formula_sha256, str) or len(formula_sha256) != 64:
        raise ValueError("formula_sha256 must be a SHA-256 hex digest")
    normalized: list[list[int]] = []
    for edge in canonical_movable_edges:
        if len(edge) != 2:
            raise ValueError("each canonical movable edge must have two endpoints")
        u, v = edge
        if type(u) is not int or type(v) is not int or not (0 <= u < v < canonical_order):
            raise ValueError("movable edges must be normalized canonical endpoint pairs")
        normalized.append([u, v])
    if len({tuple(edge) for edge in normalized}) != len(normalized):
        raise ValueError("canonical movable edges must be unique")
    payload = {
        "schema_version": 2,
        "canonical_graph_sha256": canonical_graph_sha256,
        "canonical_order": canonical_order,
        "formula_sha256": formula_sha256,
        "canonical_movable_edges": sorted(normalized),
        "solver": solver,
        "solver_version": solver_version,
        "budget": budget,
        "task_kind": task_kind,
        "canonicalization_policy": canonicalization_policy,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


class ExperimentLedger:
    """A JSONL ledger; inconclusive runs never suppress exact retries."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        result: list[dict[str, Any]] = []
        for line_number, line in enumerate(
            self.path.read_text(encoding="utf-8").splitlines(), 1
        ):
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
        return any(
            row["experiment_id"] == identity and row["status"] in TERMINAL_STATUSES
            for row in self.records()
        )

    def completed_record(self, identity: str) -> dict[str, Any] | None:
        """Return the latest proof-backed terminal record for an exact identity."""
        matches = [
            row for row in self.records()
            if row["experiment_id"] == identity and row["status"] in TERMINAL_STATUSES
        ]
        return matches[-1] if matches else None

    def append(self, record: dict[str, Any]) -> None:
        if not isinstance(record.get("experiment_id"), str) or not isinstance(
            record.get("status"), str
        ):
            raise ValueError("record requires string experiment_id and status")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\\n") as stream:
            stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\\n")
