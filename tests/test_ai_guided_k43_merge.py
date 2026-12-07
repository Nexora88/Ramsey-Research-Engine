from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.merge_ai_guided_k43_checkpoints import merge_cube_artifacts


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_worker(
    root: Path,
    index: int,
    *,
    status: str = "unknown",
    terminal: bool = False,
) -> None:
    artifact = root / f"rre-ai-guided-k43-cube-{index}"
    cube_id = f"cube-{index:04d}"
    cube_dir = artifact / cube_id
    cube_dir.mkdir(parents=True)

    manifest = {
        "schema": "rre.ai-guided-exact-k43-cube-manifest/v1",
        "vertices": 43,
        "cube_depth": 1,
        "cube_count": 2,
        "formula_sha256": "formula-hash",
        "split_variables": [[0, 1]],
        "cubes": [
            {"cube_id": "cube-0000", "index": 0, "assignment": [False]},
            {"cube_id": "cube-0001", "index": 1, "assignment": [True]},
        ],
    }
    metadata = {
        "schema": "rre.ai-guided-exact-k43/v1",
        "vertices": 43,
        "formula": "unrestricted; no structural constraints; no symmetry breaking",
        "cube_depth": 1,
        "split_variables": [[0, 1]],
        "source_core_sha256": "source-hash",
        "formula_sha256": "formula-hash",
    }
    record = {
        "cube_id": cube_id,
        "cube_assignment": manifest["cubes"][index]["assignment"],
        "status": status,
        "terminal": terminal,
        "formula_sha256": "formula-hash",
    }
    if terminal and status == "sat":
        witness = cube_dir / "witness.graph6"
        witness.write_bytes(b"verified-graph6")
        record.update({
            "graph6_sha256": _digest(witness),
            "verification": {"valid": True},
        })
    elif terminal and status == "unsat":
        proof = cube_dir / "cube.drup"
        cnf = cube_dir / "cube.cnf"
        proof.write_text("0\n", encoding="ascii")
        cnf.write_text("p cnf 1 1\n1 0\n", encoding="ascii")
        record.update({
            "proof_verified_internal": True,
            "proof_verified_external": True,
            "proof_sha256": _digest(proof),
            "cube_cnf_sha256": _digest(cnf),
        })

    (artifact / "cube_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    checkpoint = {**metadata, "cubes": {cube_id: record}}
    (artifact / "checkpoint.json").write_text(json.dumps(checkpoint), encoding="utf-8")


def test_merge_keeps_global_unknown_when_any_cube_is_missing(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    result = merge_cube_artifacts(tmp_path, tmp_path / "merged")

    assert result["status"] == "unknown"
    assert result["completed_cubes"] == 1
    assert result["per_cube_status"] == {
        "cube-0000": "unknown",
        "cube-0001": "missing",
    }


def test_merge_accepts_unsat_only_with_both_proof_checks_and_matching_files(tmp_path):
    _write_worker(tmp_path, 0, status="unsat", terminal=True)
    _write_worker(tmp_path, 1, status="unsat", terminal=True)
    result = merge_cube_artifacts(tmp_path, tmp_path / "merged")

    assert result["status"] == "unsat"
    assert result["all_unsat_proofs_externally_verified"] is True
    merged = json.loads((tmp_path / "merged" / "checkpoint.json").read_text())
    assert set(merged["cubes"]) == {"cube-0000", "cube-0001"}


def test_merge_accepts_sat_only_with_verified_witness_and_matching_hash(tmp_path):
    _write_worker(tmp_path, 0, status="sat", terminal=True)
    _write_worker(tmp_path, 1, status="unknown", terminal=False)
    result = merge_cube_artifacts(tmp_path, tmp_path / "merged")

    assert result["status"] == "sat"
    assert result["sat_witness"]["verification"]["valid"] is True


def test_merge_rejects_terminal_unsat_without_external_verification(tmp_path):
    _write_worker(tmp_path, 0, status="unsat", terminal=True)
    _write_worker(tmp_path, 1, status="unsat", terminal=True)
    checkpoint_path = tmp_path / "rre-ai-guided-k43-cube-1" / "checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_text())
    checkpoint["cubes"]["cube-0001"]["proof_verified_external"] = False
    checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")

    import pytest

    with pytest.raises(ValueError, match="terminal UNSAT lacks both proof checks"):
        merge_cube_artifacts(tmp_path, tmp_path / "merged")
