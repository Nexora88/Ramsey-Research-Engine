from __future__ import annotations

from scripts.audit_ge_2022_example_6_2_matrix import enumerate_example


def test_matrix_enumerator_reproduces_example_61_and_detects_example_62_count() -> None:
    first = enumerate_example()
    second = enumerate_example((21, 22))

    assert first["five_subsets_examined"] == 962_598
    assert first["red_count"] == 4
    assert first["blue_count"] == 9

    assert second["five_subsets_examined"] == 962_598
    assert second["red_count"] == 1
    assert second["blue_count"] == 11
    assert second["red_k5s"] == [[0, 1, 2, 22, 23]]

    inherited = {tuple(x) for x in first["blue_k5s"]}
    observed = {tuple(x) for x in second["blue_k5s"]}
    assert inherited <= observed
    assert observed - inherited == {
        (13, 16, 17, 21, 22),
        (16, 17, 21, 22, 25),
    }
    assert all(21 in x and 22 in x for x in observed - inherited)
