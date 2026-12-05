import json

import pytest

from rre.certificate import export_certificate, import_certificate
from rre.graph import Graph


def _write(tmp_path, data):
    path = tmp_path / "graph.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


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


@pytest.mark.parametrize("mutation, exception, message", [
    (lambda d: d.update(vertices=True), ValueError, "vertices"),
    (lambda d: d.update(schema_version=True), ValueError, "version"),
    (lambda d: d.update(edges=[[0, 1.0]]), TypeError, "integers"),
    (lambda d: d.update(edges=[[1, 0]]), ValueError, "0 <= u < v"),
    (lambda d: d.update(edges=[[0, 1], [0, 1]]), ValueError, "sorted and unique"),
    (lambda d: d.update(color_convention={"red": "non-edge"}), ValueError, "color convention"),
    (lambda d: d.update(generator=[]), TypeError, "generator metadata"),
    (lambda d: d.update(verification={"valid": False}), ValueError, "recomputation"),
    (lambda d: d["verification"].update(valid=1), ValueError, "recomputation"),
])
def test_certificate_rejects_malformed_metadata(tmp_path, mutation, exception, message):
    graph = Graph.from_edges(5, [])
    path = tmp_path / "valid.json"
    export_certificate(graph, path)
    data = json.loads(path.read_text())
    mutation(data)
    with pytest.raises(exception, match=message):
        import_certificate(_write(tmp_path, data))


def test_certificate_rejects_duplicate_json_keys(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"schema":"rre.graph-certificate","schema":"other"}',
                    encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        import_certificate(path)
