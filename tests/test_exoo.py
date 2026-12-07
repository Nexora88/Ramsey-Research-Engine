import json
from itertools import combinations
from pathlib import Path

from rre.exoo import exoo_k43_seed_family
from rre.verify import verify_graph


def _monochromatic_k5_vertex_sets(graph):
    red = graph.adjacency
    full = (1 << graph.n) - 1
    blue = tuple((~row) & full & ~(1 << i) for i, row in enumerate(red))
    red_sets = []
    blue_sets = []
    for vertices in combinations(range(graph.n), 5):
        mask = sum(1 << vertex for vertex in vertices)
        if all((red[vertex] & mask).bit_count() == 4 for vertex in vertices):
            red_sets.append(list(vertices))
        if all((blue[vertex] & mask).bit_count() == 4 for vertex in vertices):
            blue_sets.append(list(vertices))
    return red_sets, blue_sets


def test_exoo_2022_k43_variations_match_literal_exhaustive_counts():
    seeds = dict(exoo_k43_seed_family())
    assert set(seeds) == {
        "exoo-cyclic-43",
        "exoo-same-flips-no-deletion",
        "exoo-same-flips-plus-21-22",
    }
    assert tuple(map(len, _monochromatic_k5_vertex_sets(seeds["exoo-cyclic-43"]))) == (43, 0)
    assert tuple(map(len, _monochromatic_k5_vertex_sets(seeds["exoo-same-flips-no-deletion"]))) == (4, 9)
    assert tuple(map(len, _monochromatic_k5_vertex_sets(seeds["exoo-same-flips-plus-21-22"]))) == (1, 11)


def test_exoo_seed_family_is_deterministic_and_not_mislabeled_as_witness():
    first = exoo_k43_seed_family()
    second = exoo_k43_seed_family()
    assert [(name, graph.digest()) for name, graph in first] == [
        (name, graph.digest()) for name, graph in second
    ]
    assert all(not verify_graph(graph)["valid"] for _, graph in first)


def test_example_62_full_exhaustive_certificate_matches_graph():
    graph = dict(exoo_k43_seed_family())["exoo-same-flips-plus-21-22"]
    certificate_path = (
        Path(__file__).resolve().parents[1]
        / "docs"
        / "EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json"
    )
    certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
    assert certificate["source"]["example_6_2_reported"]["red_k5"] == 1
    assert certificate["source"]["example_6_2_reported"]["blue_k5"] == 8
    red_sets, blue_sets = _monochromatic_k5_vertex_sets(graph)
    first_variation = dict(exoo_k43_seed_family())["exoo-same-flips-no-deletion"]
    first_red_sets, first_blue_sets = _monochromatic_k5_vertex_sets(first_variation)
    first_certificate = certificate["verification"]["example_6_1_recomputed"]
    assert first_red_sets == first_certificate["red_k5_vertex_sets"]
    assert first_blue_sets == first_certificate["blue_k5_vertex_sets"]
    assert len(first_red_sets) == 4
    assert len(first_blue_sets) == 9
    assert red_sets == certificate["verification"]["red_k5_vertex_sets"]
    assert blue_sets == certificate["verification"]["blue_k5_vertex_sets"]
    assert len(red_sets) == 1
    assert len(blue_sets) == 11
    assert len(certificate["verification"]["blue_k5_vertex_sets_already_present_in_example_6_1"]) == 9
    assert len(certificate["verification"]["blue_k5_vertex_sets_created_by_edge_21_22_flip"]) == 2
