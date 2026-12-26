from itertools import combinations

from rre.graph import Graph
from rre.landscape import monochromatic_k5_energy


def test_exact_energy_counts_red_and_blue_k5_separately():
    red_k5 = Graph.from_edges(5, combinations(range(5), 2))
    blue_k5 = Graph.from_edges(5, [])
    mixed = Graph.from_edges(5, [(0, 1), (0, 2), (1, 2), (3, 4)])
    assert monochromatic_k5_energy(red_k5) == 1
    assert monochromatic_k5_energy(blue_k5) == 1
    assert monochromatic_k5_energy(mixed) == 0


def test_exact_energy_counts_all_monochromatic_k5_subsets():
    red = list(combinations(range(6), 2))
    graph = Graph.from_edges(6, red)
    assert monochromatic_k5_energy(graph) == 6


def test_shared_start_campaign_archives_all_move_families_and_hashes(tmp_path):
    from pathlib import Path

    from rre.graph6 import decode_graph6_catalog
    from rre.landscape import run_energy_landscape_campaign

    catalog = Path(__file__).resolve().parents[1] / "data" / "mckay_r55_42some.graph6"
    source = decode_graph6_catalog(catalog.read_bytes())[0]
    summary = run_energy_landscape_campaign(
        (source,),
        tmp_path,
        starts=1,
        proposals_per_start=1,
        local_probe_trials=1,
        escape_steps=1,
        perturbation_edges=1,
        seed=7,
    )
    assert set(summary["families"]) == {"four-cycle", "kempe-cycle", "multi-edge"}
    assert all(item["runs"] == 1 for item in summary["families"].values())
    assert (tmp_path / "energy_landscape.json").is_file()
    assert (tmp_path / "energy_landscape.sha256").is_file()
