from __future__ import annotations

import hashlib
import io
import itertools
import json
from pathlib import Path

import pytest

from rre.catalog_audit import encode_graph6
from rre.graph import Graph
from rre.sat import build_r55_cnf, write_dimacs
from scripts import merge_ai_guided_k43_checkpoints as merger


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_worker(
    root: Path,
    index: int,
    *,
    status: str = "unknown",
    terminal: bool = False,
    proof_bytes: bytes = b"0\n",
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
        "unit_literals": [-1 if index == 0 else 1],
        "status": status,
        "terminal": terminal,
        "formula_sha256": "formula-hash",
    }
    if terminal and status == "sat":
        graph = Graph.from_edges(43, [])
        witness = cube_dir / "witness.graph6"
        witness.write_bytes(encode_graph6(graph) + b"\n")
        record.update({
            "graph_sha256": graph.digest(),
            "graph6_sha256": _digest(witness),
            # The merger must not trust this stored flag; it re-runs verify_graph.
            "verification": {"valid": True},
        })
    elif terminal and status == "unsat":
        proof = cube_dir / "cube.drup"
        cnf = cube_dir / "cube.cnf"
        proof.write_bytes(proof_bytes)
        # Contradictory unit clauses make the empty clause a valid DRUP step.
        cnf.write_text(
            "p cnf 1 3\n1 0\n-1 0\n"
            + ("-1" if index == 0 else "1")
            + " 0\n",
            encoding="ascii",
        )
        record.update({
            "proof_verified_internal": False,
            "proof_verified_external": False,
            "proof_sha256": _digest(proof),
            "cube_cnf_sha256": _digest(cnf),
        })

    (artifact / "cube_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    checkpoint = {**metadata, "cubes": {cube_id: record}}
    (artifact / "checkpoint.json").write_text(json.dumps(checkpoint), encoding="utf-8")


def _stub_external_checker(monkeypatch):
    monkeypatch.setattr(
        merger,
        "verify_with_drat_trim",
        lambda *args, **kwargs: {"verified": True, "status": "verified"},
    )
    monkeypatch.setattr(merger, "_validate_cube_cnf", lambda *args, **kwargs: None)


def test_merge_keeps_global_unknown_when_any_cube_is_missing(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    result = merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")

    assert result["status"] == "unknown"
    assert result["observed_cubes"] == 1
    assert result["completed_cubes"] == 0
    assert result["incomplete_cubes"] == 2
    assert result["per_cube_status"] == {
        "cube-0000": "incomplete",
        "cube-0001": "missing",
    }
    assert result["per_cube_checkpoint_status"] == {
        "cube-0000": "unknown",
        "cube-0001": "missing",
    }


def test_merge_rechecks_all_unsat_proofs_instead_of_trusting_saved_flags(tmp_path, monkeypatch):
    _stub_external_checker(monkeypatch)
    _write_worker(tmp_path, 0, status="unsat", terminal=True)
    _write_worker(tmp_path, 1, status="unsat", terminal=True)
    result = merger.merge_cube_artifacts(
        tmp_path, tmp_path / "merged", drat_trim_checker="pinned-drat-trim"
    )

    assert result["status"] == "unsat"
    assert result["all_unsat_proofs_externally_verified"] is True
    merged = json.loads((tmp_path / "merged" / "checkpoint.json").read_text())
    assert set(merged["cubes"]) == {"cube-0000", "cube-0001"}
    assert all(
        item["restore_validation"]["drup_internal_rechecked"]
        and item["restore_validation"]["drat_trim_external_rechecked"]
        for item in merged["cubes"].values()
    )


def test_merge_redecodes_and_rechecks_sat_witness(tmp_path, monkeypatch):
    _write_worker(tmp_path, 0, status="sat", terminal=True)
    monkeypatch.setattr(
        merger, "verify_graph", lambda graph: {"valid": True, "method": "test-double"}
    )
    result = merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")

    assert result["status"] == "sat"
    assert result["sat_witness"]["restore_validation"]["sat_witness_rechecked"] is True


def test_merge_rejects_corrupt_drup_even_if_saved_flags_claim_success(tmp_path, monkeypatch):
    _stub_external_checker(monkeypatch)
    _write_worker(
        tmp_path, 0, status="unsat", terminal=True, proof_bytes=b"not-a-proof\n"
    )
    _write_worker(tmp_path, 1, status="unknown", terminal=False)

    with pytest.raises(ValueError, match="failed internal recheck"):
        merger.merge_cube_artifacts(
            tmp_path, tmp_path / "merged", drat_trim_checker="pinned-drat-trim"
        )


def test_cube_cnf_rebuild_rejects_formula_or_unit_drift(tmp_path):
    formula = build_r55_cnf(5, symmetry_breaking=False)
    base = io.StringIO()
    write_dimacs(formula, base)
    manifest = {
        "formula_sha256": hashlib.sha256(base.getvalue().encode("ascii")).hexdigest(),
        "split_variables": [[0, 1]],
    }
    units = merger._cube_literals(formula.variables, [(0, 1)], (False,))
    record = {"unit_literals": units}
    cnf = tmp_path / "cube.cnf"
    merger._write_cube_dimacs(formula, units, cnf)

    merger._validate_cube_cnf(cnf, manifest, record, [False], formula)

    cnf.write_text(cnf.read_text(encoding="ascii") + "0\\n", encoding="ascii")
    with pytest.raises(ValueError, match="not the exact unrestricted base formula"):
        merger._validate_cube_cnf(cnf, manifest, record, [False], formula)


def test_manifest_rejects_duplicate_cube_assignments(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    manifest_path = tmp_path / "rre-ai-guided-k43-cube-0" / "cube_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cubes"][1]["assignment"] = [False]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="disjoint, exhaustive"):
        merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")


def test_manifest_rejects_missing_boolean_cube(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    manifest_path = tmp_path / "rre-ai-guided-k43-cube-0" / "cube_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cube_count"] = 1
    manifest["cubes"] = manifest["cubes"][:1]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match=r"2\*\*cube_depth"):
        merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")


def test_manifest_rejects_repeated_split_variable(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    manifest_path = tmp_path / "rre-ai-guided-k43-cube-0" / "cube_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cube_depth"] = 2
    manifest["cube_count"] = 4
    manifest["split_variables"] = [[0, 1], [0, 1]]
    manifest["cubes"] = [
        {"cube_id": f"cube-{i:04d}", "index": i, "assignment": list(bits)}
        for i, bits in enumerate(itertools.product((False, True), repeat=2))
    ]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="split variables are not unique"):
        merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")


def test_manifest_rejects_non_boolean_assignment_values(tmp_path):
    _write_worker(tmp_path, 0, status="unknown", terminal=False)
    manifest_path = tmp_path / "rre-ai-guided-k43-cube-0" / "cube_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["cubes"][0]["assignment"] = [0]
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="disjoint, exhaustive"):
        merger.merge_cube_artifacts(tmp_path, tmp_path / "merged")
