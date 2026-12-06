from scripts.audit_ge_2022_example_6_2 import monochromatic_k5s


def test_ge_et_al_example_6_1_matches_all_published_tuples():
    result = monochromatic_k5s()
    assert result["red"] == [
        [0, 1, 2, 22, 23],
        [0, 1, 21, 22, 23],
        [0, 1, 21, 22, 42],
        [0, 20, 21, 22, 42],
    ]
    assert result["blue"] == [
        [0, 6, 11, 15, 32],
        [0, 6, 11, 17, 32],
        [0, 8, 11, 17, 32],
        [0, 11, 15, 26, 32],
        [0, 11, 17, 26, 32],
        [0, 11, 17, 28, 32],
        [0, 11, 26, 32, 35],
        [0, 11, 26, 32, 37],
        [0, 11, 28, 32, 37],
    ]


def test_ge_et_al_example_6_2_has_eleven_blue_not_eight():
    result = monochromatic_k5s(((21, 22),))
    assert result["red"] == [[0, 1, 2, 22, 23]]
    assert result["blue"] == [
        [0, 6, 11, 15, 32],
        [0, 6, 11, 17, 32],
        [0, 8, 11, 17, 32],
        [0, 11, 15, 26, 32],
        [0, 11, 17, 26, 32],
        [0, 11, 17, 28, 32],
        [0, 11, 26, 32, 35],
        [0, 11, 26, 32, 37],
        [0, 11, 28, 32, 37],
        [13, 16, 17, 21, 22],
        [16, 17, 21, 22, 25],
    ]
