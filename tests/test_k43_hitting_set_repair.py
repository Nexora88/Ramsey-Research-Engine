from scripts.run_k43_hitting_set_repair import greedy_hitting_set


def test_greedy_hitting_set_covers_every_violation():
    groups = [
        (0, 1, 2, 3, 4),
        (0, 5, 6, 7, 8),
        (0, 9, 10, 11, 12),
        (13, 14, 15, 16, 17),
        (13, 18, 19, 20, 21),
    ]
    selected = greedy_hitting_set(groups)
    assert selected == sorted(selected)
    assert all(set(group).intersection(selected) for group in groups)
    assert 0 in selected
    assert 13 in selected


def test_greedy_hitting_set_is_deterministic():
    groups = [(2, 3, 4, 5, 6), (2, 7, 8, 9, 10), (11, 12, 13, 14, 15)]
    assert greedy_hitting_set(groups) == greedy_hitting_set(groups)


def test_empty_violation_family_needs_no_movable_vertices():
    assert greedy_hitting_set([]) == []
