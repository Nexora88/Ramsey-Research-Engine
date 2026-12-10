from rre.graph import Graph
from rre.paper_reproduction import PAPER_CENSUS_COUNTS, is_r45_graph, r55_degree_bounds


def test_r45_validator_checks_red_k4_and_blue_k5_independently():
    assert is_r45_graph(Graph.from_edges(4, []))
    assert not is_r45_graph(Graph.from_edges(5, []))  # blue K5
    complete = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    assert not is_r45_graph(Graph.from_edges(5, complete))  # red K4


def test_published_r55_degree_interval_from_r45_equals_25():
    assert r55_degree_bounds(43) == (18, 24)
    assert r55_degree_bounds(46) == (21, 24)


def test_paper_high_edge_census_transcription_is_versioned():
    assert PAPER_CENSUS_COUNTS[21] == {107: 31}
    assert PAPER_CENSUS_COUNTS[22] == {114: 133, 113: 30_976}
    assert PAPER_CENSUS_COUNTS[23] == {122: 2, 121: 119, 120: 7_800, 119: 332_778}
    assert PAPER_CENSUS_COUNTS[24] == {132: 2, 131: 3, 130: 32, 129: 147, 128: 843, 127: 3_401}
