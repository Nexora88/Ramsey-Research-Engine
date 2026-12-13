import os
import shutil
import sys

import pytest

from rre.canonical import (
    canonicalize_edge_set,
    canonicalize_graphs,
    deduplicate_graphs,
    verify_isomorphism_mapping,
)
from rre.graph import Graph
from rre.graph6 import decode_graph6_extended, encode_graph6_extended


def _echo_labelg(tmp_path):
    script = tmp_path / "labelg.py"
    script.write_text(
        "#!" + sys.executable + "\n"
        "import sys\n"
        "for line in sys.stdin.buffer:\n"
        "    sys.stdout.buffer.write(line)\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    return str(script)


def test_mapping_verifier_checks_bijection_and_all_edges():
    path = Graph.from_edges(4, [(0, 1), (1, 2)])
    same = Graph.from_edges(4, [(0, 1), (1, 2)])
    different = Graph.from_edges(4, [(0, 1), (2, 3)])
    assert verify_isomorphism_mapping(path, same, {0: 0, 1: 1, 2: 2, 3: 3})
    assert not verify_isomorphism_mapping(path, same, {0: 0, 1: 1, 2: 1, 3: 3})
    assert not verify_isomorphism_mapping(path, different, {0: 0, 1: 1, 2: 2, 3: 3})


def test_missing_labelg_is_reported_explicitly():
    with pytest.raises(RuntimeError, match="labelg executable not found"):
        canonicalize_graphs([Graph.from_edges(4, [])], executable="rre-no-such-labelg")


def test_duplicate_mappings_are_independently_verified(tmp_path):
    graph = Graph.from_edges(4, [(0, 1), (1, 2)])
    representatives, matches = deduplicate_graphs(
        [graph, graph], executable=_echo_labelg(tmp_path), colour_policy="fixed"
    )
    assert representatives == [0]
    assert len(matches) == 1
    assert verify_isomorphism_mapping(graph, graph, dict(matches[0].mapping))


def test_movable_edges_are_rewritten_to_canonical_coordinates(tmp_path):
    nx = pytest.importorskip("networkx")
    if nx.__version__ != "3.4.2":
        pytest.skip("RRE pins networkx 3.4.2 for canonical mapping verification")
    core = Graph.from_edges(4, [(0, 1), (1, 2)])
    result = canonicalize_edge_set(
        core, [(0, 4), (1, 4)], movable_vertices=[0, 1],
        executable=_echo_labelg(tmp_path),
        colour_policy="swap", allow_appended_vertex=True,
    )
    assert len(result.canonical_movable_edges) == 2
    assert all(v == 4 for _, v in result.canonical_movable_edges)
    assert all(0 <= u < 4 for u, _ in result.canonical_movable_edges)
    assert len(dict(result.input_to_canonical)) == 4


def test_real_nauty_canonicalizes_relabelled_graphs_when_available():
    if shutil.which("labelg") is None:
        if os.environ.get("RRE_REQUIRE_LABELG") == "1":
            pytest.fail("the canonicalization CI job must install and expose real nauty labelg")
        pytest.skip("real nauty labelg is not installed in this workflow")
    first = Graph.from_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4)])
    relabelled = Graph.from_edges(6, [(5, 3), (3, 1), (1, 4), (4, 2)])
    records = canonicalize_graphs([first, relabelled])
    assert records[0].canonical_graph6 == records[1].canonical_graph6

    movable_first = [(0, 6), (1, 6)]
    movable_relabelled = [(5, 6), (3, 6)]
    mapped_first = canonicalize_edge_set(
        first, movable_first, movable_vertices=[0, 1],
        colour_policy="swap", allow_appended_vertex=True
    )
    mapped_relabelled = canonicalize_edge_set(
        relabelled, movable_relabelled, movable_vertices=[5, 3],
        colour_policy="swap", allow_appended_vertex=True,
    )
    assert mapped_first.record.canonical_sha256 == mapped_relabelled.record.canonical_sha256
    assert mapped_first.canonical_movable_edges == mapped_relabelled.canonical_movable_edges
    assert mapped_first.canonical_graph.digest() == mapped_relabelled.canonical_graph.digest()


def test_extended_graph6_round_trips_marked_graph_sizes():
    graph = Graph.from_edges(252, [(0, 251), (7, 100), (120, 200)])
    encoded = encode_graph6_extended(graph)
    assert encoded.startswith(b"~")
    decoded = decode_graph6_extended(encoded)
    assert decoded.digest() == graph.digest()


def test_truncated_labelg_output_reports_exact_record_bytes(tmp_path):
    script = tmp_path / "truncated_labelg.py"
    script.write_text(
        "#!" + sys.executable + chr(10)
        + "import sys" + chr(10)
        + "sys.stdin.buffer.read()" + chr(10)
        + "sys.stdout.buffer.write(bytes([87]) + bytes([63]) * 44 + bytes([10]))"
        + chr(10),
        encoding="utf-8",
    )
    script.chmod(0o755)
    graph = Graph.from_edges(24, [])
    with pytest.raises(
        ValueError,
        match=r"record_index=0.*expected_order=24.*output_length=45.*output_hex=",
    ):
        canonicalize_graphs([graph], executable=str(script), colour_policy="fixed")
def test_real_labelg_preserves_order24_graph6_payload_when_available():
    if shutil.which("labelg") is None:
        if os.environ.get("RRE_REQUIRE_LABELG") == "1":
            pytest.fail("the canonicalization CI job must install and expose real nauty labelg")
        pytest.skip("real nauty labelg is not installed in this workflow")

    # Empty, complete, cycle, and a deterministic 11-regular circulant (132 edges).
    empty = Graph.from_edges(24, [])
    complete = Graph.from_edges(24, [(u, v) for u in range(24) for v in range(u + 1, 24)])
    cycle = Graph.from_edges(24, [(i, (i + 1) % 24) for i in range(24)])
    circulant_edges = {
        (min(i, (i + d) % 24), max(i, (i + d) % 24))
        for i in range(24) for d in (1, 2, 3, 4, 5, 12)
    }
    circulant = Graph.from_edges(24, sorted(circulant_edges))
    assert len(circulant.edges()) == 132

    for graph in (empty, complete, cycle, circulant):
        encoded = encode_graph6_extended(graph)
        assert len(encoded) == 47  # one order byte + 46 six-bit payload bytes
        decoded = decode_graph6_extended(encoded)
        assert decoded.digest() == graph.digest()

    records = canonicalize_graphs([empty, complete, cycle, circulant])
    assert len(records) == 4
    for record in records:
        raw = record.canonical_graph6.encode("ascii")
        assert len(raw) == 47
        assert decode_graph6_extended(raw).n == 24
