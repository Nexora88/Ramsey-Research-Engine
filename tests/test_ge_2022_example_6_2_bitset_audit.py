from __future__ import annotations

from scripts.audit_ge_2022_example_6_2_bitset import enumerate_k5s


def test_independent_bitset_audit_matches_exhaustive_paper_counts() -> None:
    example_61 = enumerate_k5s()
    example_62 = enumerate_k5s(((21, 22),))

    assert example_61["five_subsets_examined"] == 962_598
    assert example_61["example_6_1"]["red_count"] == 4
    assert example_61["example_6_1"]["blue_count"] == 9

    assert example_62["five_subsets_examined"] == 962_598
    assert example_62["example_6_2"]["red_count"] == 1
    assert example_62["example_6_2"]["blue_count"] == 11
    assert [13, 16, 17, 21, 22] in example_62["example_6_2"]["blue_k5s"]
    assert [16, 17, 21, 22, 25] in example_62["example_6_2"]["blue_k5s"]
    assert example_62["example_6_2"]["red_k5s"] == [[0, 1, 2, 22, 23]]
    assert len(example_62["result_sha256"]) == 64
