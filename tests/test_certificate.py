import json

import pytest

from rre.certificate import export_certificate, import_certificate
from rre.graph import Graph


def test_certificate_round_trip(tmp_path):
    graph = Graph.from_edges(6, [(0, 1), (1, 2), (3, 4)])
    path = tmp_path / "graph.json"
    export_certificate(graph, path, {"name": "test"})
    loaded = import_certificate(path)
    assert loaded == graph


def test_certificate_rejects_hash_tampering(tmp_path):
    path = tmp_path / "graph.json"
    export_certificate(Graph.from_edges(5, []), path)
    data = json.loads(path.read_text())
    data["edges"] = [[0, 1]]
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="hash mismatch"):
        import_certificate(path)
