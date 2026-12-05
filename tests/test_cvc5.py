from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from rre.cvc5_solver import run_cvc5, run_cvc5_smt2
from rre.external_alethe import CARCARA_COMMIT, verify_with_carcara


def test_cvc5_finds_and_exports_verified_k5_model(tmp_path):
    result = run_cvc5(5, tmp_path / "cvc5")
    assert result["status"] == "sat"
    assert result["model_verified"] is True
    assert Path(result["model_path"]).is_file()
    assert Path(result["candidate_path"]).is_file()
    model = json.loads(Path(result["model_path"]).read_text(encoding="utf-8"))
    assert model["vertices"] == 5
    assert model["verified"] is True


def test_cvc5_exports_alethe_for_small_unsat_formula(tmp_path):
    smt2 = tmp_path / "contradiction.smt2"
    smt2.write_text(
        "(set-logic QF_UF)\n"
        "(declare-fun a () Bool)\n"
        "(assert a)\n"
        "(assert (not a))\n"
        "(check-sat)\n",
        encoding="utf-8",
    )
    result = run_cvc5_smt2(smt2, tmp_path / "proof")
    assert result["status"] == "unsat"
    assert result["proof_path"] is not None
    assert Path(result["proof_path"]).is_file()
    assert Path(result["proof_path"]).stat().st_size > 0
    assert result["proof_verified_by_carcara"] is None


def test_carcara_requires_exact_valid_status_and_zero_exit(tmp_path, monkeypatch):
    smt2 = tmp_path / "problem.smt2"
    proof = tmp_path / "proof.alethe"
    checker = Path(sys.executable)
    smt2.write_text("(set-logic QF_UF)\n(check-sat)\n", encoding="utf-8")
    proof.write_text("(proof)\n", encoding="utf-8")

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0, "valid\n", "")

    monkeypatch.setattr("rre.external_alethe.subprocess.run", fake_run)
    result = verify_with_carcara(smt2, proof, checker)
    assert result["verified"] is True
    assert result["checker_commit"] == CARCARA_COMMIT


def test_carcara_rejects_holey_and_nonzero_results(tmp_path, monkeypatch):
    smt2 = tmp_path / "problem.smt2"
    proof = tmp_path / "proof.alethe"
    checker = Path(sys.executable)
    smt2.write_text("(set-logic QF_UF)\n(check-sat)\n", encoding="utf-8")
    proof.write_text("(proof)\n", encoding="utf-8")

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0, "holey\n", "")

    monkeypatch.setattr("rre.external_alethe.subprocess.run", fake_run)
    result = verify_with_carcara(smt2, proof, checker)
    assert result["verified"] is False
    assert result["status"] == "not_verified"


def test_carcara_timeout_is_inconclusive(tmp_path, monkeypatch):
    smt2 = tmp_path / "problem.smt2"
    proof = tmp_path / "proof.alethe"
    checker = Path(sys.executable)
    smt2.write_text("(set-logic QF_UF)\n(check-sat)\n", encoding="utf-8")
    proof.write_text("(proof)\n", encoding="utf-8")

    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], timeout=1)

    monkeypatch.setattr("rre.external_alethe.subprocess.run", fake_run)
    result = verify_with_carcara(smt2, proof, checker, timeout_seconds=1)
    assert result["status"] == "timeout"
    assert result["verified"] is False
