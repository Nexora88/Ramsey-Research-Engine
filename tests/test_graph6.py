import hashlib
from pathlib import Path

import pytest

from rre.graph6 import (
    decode_graph6,
    decode_graph6_catalog,
    decode_graph6_extended,
    encode_graph6_extended,
)
from rre.verify import verify_graph

DATA = Path(__file__).parents[1] / "data" / "exoo_r55_lower_43.graph6"
CATALOG = Path(__file__).parents[1] / "data" / "mckay_r55_42some.graph6"
EXPECTED_FILE_SHA256 = "07e8a521cb26061c2e174e2912f41c9ec52788ab0743598dfec3a6a2c7109afa"
EXPECTED_GRAPH_SHA256 = "ed60caf0ad5c27900523eefffa99a5eeaf4e37ddd86bb5dc5887557e766587c1"
CATALOG_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"


def test_exoo_42_vertex_witness_exact_verification():
    raw = DATA.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_FILE_SHA256
    graph = decode_graph6(raw)
    result = verify_graph(graph)
    assert graph.n == 42
    assert graph.edge_count == 428
    assert sorted({row.bit_count() for row in graph.adjacency}) == [19, 20, 21, 22]
    assert graph.digest() == EXPECTED_GRAPH_SHA256
    assert result["valid"] is True
    assert result["monochromatic_k5"] is None
    assert result["method"] == "exact-bitset-clique-search"


def test_mckay_catalog_source_hash_and_all_328_records():
    raw = CATALOG.read_bytes()
    assert len(raw) == 47888
    assert hashlib.sha256(raw).hexdigest() == CATALOG_SHA256
    graphs = decode_graph6_catalog(raw)
    assert len(graphs) == 328
    assert {graph.n for graph in graphs} == {42}
    assert all(verify_graph(graph)["valid"] for graph in graphs)


def test_graph6_header_and_single_record():
    graph = decode_graph6(b">>graph6<<Bo\n")
    assert graph.n == 3
    assert graph.edge_count == 2


@pytest.mark.parametrize("payload", [
    b"", b"i", b"~", b"B~", b"B_\nB_",
])
def test_rejects_invalid_graph6(payload):
    with pytest.raises(ValueError):
        decode_graph6(payload)


def test_rejects_nonzero_padding_bits():
    with pytest.raises(ValueError, match="padding"):
        decode_graph6("A~")


def test_catalog_rejects_blank_records_and_empty_data():
    with pytest.raises(ValueError):
        decode_graph6_catalog(b"")
    with pytest.raises(ValueError, match="blank"):
        decode_graph6_catalog(b"B_\n\nB_\n")


def test_extended_decoder_preserves_valid_payload_ending_in_backslash_r():
    # These are two valid graph6 payload characters, not a CR line ending.
    record = b"WHjF?cA?{b|ECIQHeSozepfH|BOJjG}ucVwibQf^ONTl\\\\r"
    graph = decode_graph6_extended(record)
    assert graph.n == 24
    assert encode_graph6_extended(graph) == record
    assert decode_graph6_extended(record + b"\\r\\n").digest() == graph.digest()
