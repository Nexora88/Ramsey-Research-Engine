from rre.proof import read_dimacs, verify_drup, verify_drup_files


def test_accepts_unit_refutation_of_contradictory_units():
    valid, message = verify_drup([(1,), (-1,)], ["0"], variable_count=1)
    assert valid
    assert "empty clause" in message


def test_rejects_non_rup_addition():
    valid, message = verify_drup([(1, 2)], ["1 0", "0"], variable_count=2)
    assert not valid
    assert "not RUP" in message


def test_requires_empty_clause():
    valid, message = verify_drup([(1,), (-1,)], [], variable_count=1)
    assert not valid
    assert "empty clause" in message


def test_rejects_out_of_range_literals():
    valid, _ = verify_drup([(2,)], ["0"], variable_count=1)
    assert not valid



def test_dimacs_file_and_drup_file_verification(tmp_path):
    cnf = tmp_path / "contradiction.cnf"
    proof = tmp_path / "contradiction.drup"
    cnf.write_text("p cnf 1 2\\n1 0\\n-1 0\\n", encoding="ascii")
    proof.write_text("0\\n", encoding="ascii")
    variables, clauses = read_dimacs(cnf)
    assert variables == 1
    assert clauses == [(1,), (-1,)]
    assert verify_drup_files(cnf, proof)[0]


def test_dimacs_rejects_clause_count_mismatch(tmp_path):
    cnf = tmp_path / "invalid.cnf"
    cnf.write_text("p cnf 1 2\\n1 0\\n", encoding="ascii")
    import pytest

    with pytest.raises(ValueError, match="clause count"):
        read_dimacs(cnf)
