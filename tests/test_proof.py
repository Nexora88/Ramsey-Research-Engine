from rre.proof import verify_drup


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
