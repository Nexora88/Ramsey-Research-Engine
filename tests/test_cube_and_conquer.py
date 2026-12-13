from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from rre import cube_and_conquer as cc


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_enumerate_cubes_is_complete_and_disjoint():
    cubes = cc.enumerate_cubes([1, 3], 3)
    assert len(cubes) == 4
    assert set(cubes) == {(-1, -3), (-1, 3), (1, -3), (1, 3)}


@pytest.mark.parametrize("variables", [[1, 1], [0], [4]])
def test_enumerate_cubes_rejects_invalid_split_variables(variables):
    with pytest.raises(ValueError):
        cc.enumerate_cubes(variables, 3)


def test_write_child_cnf_adds_cube_units(tmp_path):
    parent = tmp_path / "parent.cnf"
    child = tmp_path / "child.cnf"
    parent.write_text("p cnf 2 1\n1 2 0\n", encoding="ascii")
    digest = cc.write_child_cnf(parent, [-1], child)
    assert digest == _sha(child)
    assert child.read_text(encoding="ascii") == "p cnf 2 2\n1 2 0\n-1 0\n"


def test_cube_campaign_requires_full_partition_and_all_external_proofs(tmp_path, monkeypatch):
    parent = tmp_path / "parent.cnf"
    parent.write_text("p cnf 1 0\n", encoding="ascii")
    checker = tmp_path / "drat-trim"
    checker.write_text("test checker placeholder", encoding="ascii")
    records = []
    for index, assumptions in enumerate(cc.enumerate_cubes([1], 1)):
        child = tmp_path / f"cube-{index}.cnf"
        proof = tmp_path / f"cube-{index}.drat"
        cc.write_child_cnf(parent, assumptions, child)
        proof.write_text("0\n", encoding="ascii")
        records.append({
            "assumptions": list(assumptions),
            "child_cnf": child.name,
            "child_sha256": _sha(child),
            "proof": proof.name,
            "proof_sha256": _sha(proof),
        })
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "schema": "rre.cube-campaign",
        "schema_version": 1,
        "parent_cnf": parent.name,
        "parent_sha256": _sha(parent),
        "split_variables": [1],
        "cubes": records,
    }), encoding="utf-8")

    monkeypatch.setattr(cc, "verify_with_drat_trim", lambda *args, **kwargs: {
        "status": "verified", "verified": True, "cnf_sha256": _sha(Path(args[0])),
        "proof_sha256": _sha(Path(args[1])), "checker_commit": "pinned",
        "elapsed_seconds": 0.01,
    })
    result = cc.verify_cube_campaign(manifest, drat_trim_checker=checker)
    assert result["verified"] is True
    assert result["expected_cubes"] == 2
    assert result["verified_cubes"] == 2

    payload = json.loads(manifest.read_text(encoding="utf-8"))
    payload["cubes"].pop()
    manifest.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="complete expected partition"):
        cc.verify_cube_campaign(manifest, drat_trim_checker=checker)


def test_lrat_checker_requires_explicit_marker_and_zero_exit(tmp_path, monkeypatch):
    cnf = tmp_path / "formula.cnf"
    lrat = tmp_path / "proof.lrat"
    cnf.write_text("p cnf 1 0\n", encoding="ascii")
    lrat.write_text("placeholder", encoding="ascii")

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0, "s VERIFIED\n", "")

    monkeypatch.setattr(cc.subprocess, "run", fake_run)
    result = cc.verify_lrat_with_checker(
        cnf, lrat, checker_command=[sys.executable, "{cnf}", "{lrat}"],
        success_marker="s VERIFIED",
    )
    assert result["verified"] is True
    assert result["status"] == "verified"


def test_drat_lrat_conversion_is_not_reported_as_verification(tmp_path, monkeypatch):
    cnf = tmp_path / "formula.cnf"
    drat = tmp_path / "proof.drat"
    lrat = tmp_path / "proof.lrat"
    cnf.write_text("p cnf 1 0\n", encoding="ascii")
    drat.write_text("0\n", encoding="ascii")

    def fake_run(*args, **kwargs):
        lrat.write_text("converted", encoding="ascii")
        return subprocess.CompletedProcess(args[0], 0, "conversion done", "")

    monkeypatch.setattr(cc.subprocess, "run", fake_run)
    result = cc.convert_drat_to_lrat(
        cnf, drat, lrat,
        converter_command=[sys.executable, "-c", "pass", "{cnf}", "{drat}", "{lrat}"],
    )
    assert result["converted"] is True
    assert result["status"] == "converted"
    assert "not proof verification" in result["interpretation"]
