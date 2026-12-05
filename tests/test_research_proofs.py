from pathlib import Path

from rre.research import _verify_external_proofs


def test_bare_unsat_statuses_are_not_certified(tmp_path):
    comparison = {
        "runs": {
            "sat": {"normalized_status": "unsat"},
            "smt": {"normalized_status": "unsat"},
            "cvc5": {"normalized_status": "unsat"},
        }
    }
    checks = _verify_external_proofs(
        tmp_path, 43, comparison,
        drat_trim_checker=None, carcara_checker=None,
        proof_timeout_seconds=10,
    )
    assert checks["glucose4"]["status"] == "missing_proof"
    assert checks["cvc5"]["status"] == "missing_proof"
    assert checks["z3"]["status"] == "solver_only_unsat_uncertified"
    assert not any(result["verified"] for result in checks.values())


def test_emitted_proofs_are_cross_checked_and_recorded(tmp_path, monkeypatch):
    sat_dir = tmp_path / "sat"
    cvc5_dir = tmp_path / "cvc5"
    sat_dir.mkdir()
    cvc5_dir.mkdir()
    (sat_dir / "r55-43.cnf").write_text("p cnf 1 1\n1 0\n", encoding="ascii")
    (sat_dir / "r55-43.drup").write_text("0\n", encoding="ascii")
    (cvc5_dir / "r55-43.smt2").write_text("(check-sat)\n", encoding="ascii")
    (cvc5_dir / "r55-43.alethe").write_text("(proof)\n", encoding="ascii")

    monkeypatch.setattr(
        "rre.research.verify_with_drat_trim",
        lambda *args, **kwargs: {"status": "verified", "verified": True},
    )
    monkeypatch.setattr(
        "rre.research.verify_with_carcara",
        lambda *args, **kwargs: {"status": "verified", "verified": True},
    )
    comparison = {
        "runs": {
            "sat": {"normalized_status": "unsat"},
            "smt": {"normalized_status": "unsat"},
            "cvc5": {"normalized_status": "unsat"},
        }
    }
    checks = _verify_external_proofs(
        tmp_path, 43, comparison,
        drat_trim_checker="drat-trim", carcara_checker="carcara",
        proof_timeout_seconds=10,
    )
    assert checks["glucose4"]["verified"] is True
    assert checks["cvc5"]["verified"] is True
    assert checks["z3"]["verified"] is False
    assert (tmp_path / "proof-checks" / "glucose4.json").is_file()
    assert (tmp_path / "proof-checks" / "cvc5.json").is_file()
