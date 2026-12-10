from rre.graph import Graph
from rre.paper_reproduction import is_r45_graph


def test_r45_validator_checks_red_k4_and_blue_k5_independently():
    assert is_r45_graph(Graph.from_edges(4, []))
    assert not is_r45_graph(Graph.from_edges(5, []))  # blue K5
    complete = [(u, v) for u in range(5) for v in range(u + 1, 5)]
    assert not is_r45_graph(Graph.from_edges(5, complete))  # red K4
