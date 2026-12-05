from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from rre.external_proof import DRAT_TRIM_COMMIT, verify_with_drat_trim


def _files(tmp_path: Path) -> tuple[Path, Path, Path]:
    cnf = tmp_path / "formula.cnf"
    proof = tmp_path / "proof.drup"
    checker = Path(sys.executable)
    cnf.write_text("p cnf 1 2\n1 0\n-1 0\n", encoding="ascii")
    proof.write_text("0\n", encoding="ascii")
    return cnf, proof, checker


def test_external_checker_requires_zero_exit_and_explicit_verified(tmp_path, monkeypatch):
    cnf, proof, checker = _files(tmp_path)

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0, "c done\ns VERIFIED\n", "")

    monkeypatch.setattr("rre.external_proof.subprocess.run", fake_run)
    result = verify_with_drat_trim(cnf, proof, checker)
    assert result["verified"] is True
    assert result["status"] == "verified"
    assert result["checker_commit"] == DRAT_TRIM_COMMIT
    assert len(result["checker_binary_sha256"]) == 64


@pytest.mark.parametrize(
    ("return_code", "stdout", "expected"),
    [
        (1, "s VERIFIED\n", False),
        (0, "s NOT VERIFIED\n", False),
        (0, "some other output\n", False),
    ],
)
def test_external_checker_rejects_non_verified_results(
    tmp_path, monkeypatch, return_code, stdout, expected
):
    cnf, proof, checker = _files(tmp_path)

    def fake_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], return_code, stdout, "error")

    monkeypatch.setattr("rre.external_proof.subprocess.run", fake_run)
    result = verify_with_drat_trim(cnf, proof, checker)
    assert result["verified"] is expected
    assert result["status"] == "not_verified"


def test_external_checker_timeout_is_inconclusive(tmp_path, monkeypatch):
    cnf, proof, checker = _files(tmp_path)

    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], timeout=1, output=b"partial")

    monkeypatch.setattr("rre.external_proof.subprocess.run", fake_run)
    result = verify_with_drat_trim(cnf, proof, checker, timeout_seconds=1)
    assert result["status"] == "timeout"
    assert result["verified"] is False


def test_external_checker_requires_existing_inputs(tmp_path):
    cnf, proof, checker = _files(tmp_path)
    proof.unlink()
    with pytest.raises(FileNotFoundError):
        verify_with_drat_trim(cnf, proof, checker)
