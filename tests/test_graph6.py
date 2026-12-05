import hashlib
from pathlib import Path

import pytest

from rre.graph6 import decode_graph6
from rre.verify import verify_graph


DATA = Path(__file__).parents[1] / "data" / "exoo_r55_lower_43.graph6"
EXPECTED_FILE_SHA256 = "07e8a521cb26061c2e174e2912f41c9ec52788ab0743598dfec3a6a2c7109afa"
EXPECTED_GRAPH_SHA256 = "ed60caf0ad5c27900523eefffa99a5eeaf4e37ddd86bb5dc5887557e766587c1"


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


def test_graph6_header_and_single_record():
    graph = decode_graph6(b">>graph6<<Bo\n")
    assert graph.n == 3
    assert graph.edge_count == 2


@pytest.mark.parametrize("payload", [
    b"",
    b"i",                 # no adjacency payload for 42 vertices
    b"~",                 # unsupported extended order
    b"B~",                # non-zero graph6 padding
    b"B_\nB_",           # multiple records are not accepted
])
def test_rejects_invalid_graph6(payload):
    with pytest.raises(ValueError):
        decode_graph6(payload)


def test_rejects_nonzero_padding_bits():
    # n=2 requires one bit; the remaining five padding bits must be zero.
    with pytest.raises(ValueError, match="padding"):
        decode_graph6("A~")
