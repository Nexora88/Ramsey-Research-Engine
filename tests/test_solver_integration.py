import json
import sys

import pytest

pytest.importorskip("pysat")
pytest.importorskip("z3")
pytest.importorskip("psutil")

from pysat.solvers import Glucose4

from rre.compare import run_comparison
from rre.native import native_available
from rre.proof import verify_drup
from rre.solvers import run_pysat, run_z3


def test_glucose4_runs_rre_cnf_and_writes_verified_manifest(tmp_path):
    result = run_pysat(6, tmp_path)
    assert result.status == "sat"
    assert result.solver == "Glucose4"
    assert result.solver_output_sha256
    manifest = json.loads((tmp_path / "r55-6.pysat.manifest.json").read_text())
    assert manifest["input"]["sha256"] == result.formula_sha256
    assert manifest["rre_source_revision"]
    assert manifest["solver_output"]["sha256"] == result.solver_output_sha256
    model = json.loads((tmp_path / "r55-6.model.json").read_text())
    assert model["verification"]["valid"]


def test_z3_runs_rre_smt_and_writes_verified_manifest(tmp_path):
    result = run_z3(6, tmp_path)
    assert result.status == "sat"
    assert result.solver == "Z3"
    assert result.solver_version == "4.13.0.0"
    assert result.solver_output_sha256
    manifest = json.loads((tmp_path / "r55-6.z3.manifest.json").read_text())
    assert manifest["input"]["sha256"] == result.formula_sha256
    model = json.loads((tmp_path / "r55-6.z3.model.json").read_text())
    assert model["verification"]["valid"]


@pytest.mark.skipif(sys.platform == "win32", reason="The pinned Windows Glucose4 build does not emit DRUP proof lines")
def test_glucose4_unsat_proof_is_independently_checked():
    with Glucose4(with_proof=True) as solver:
        solver.append_formula([[1, 2], [1, -2], [-1, 2], [-1, -2]])
        assert solver.solve() is False
        proof = solver.get_proof()
    valid, explanation = verify_drup([[1, 2], [1, -2], [-1, 2], [-1, -2]], proof, variable_count=2)
    assert valid, explanation



def test_isolated_dfs_sat_smt_comparison_writes_reproducible_manifest(tmp_path):
    result = run_comparison(
        6, tmp_path / "comparison", dfs_node_limit=1000,
        sat_conflict_budget=10000, smt_timeout_ms=10000,
        wall_timeout_seconds=30,
    )
    assert result["cross_solver_consistent"] is True
    expected_engines = {"dfs", "sat", "smt", "cvc5"}
    if native_available():
        expected_engines.add("dfs_native")
    assert set(result["runs"]) == expected_engines
    assert {run["normalized_status"] for run in result["runs"].values()} == {"sat"}, {engine: (run["return_code"], run["stdout"], run["stderr"]) for engine, run in result["runs"].items()}
    for run in result["runs"].values():
        assert run["return_code"] == 0
        assert run["artifact_hashes"]
    manifest = json.loads(
        (tmp_path / "comparison" / "comparison.manifest.json").read_text()
    )
    assert manifest["rre_source_revision"]
    assert manifest["vertices"] == 6
