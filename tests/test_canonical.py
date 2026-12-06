from __future__ import annotations

import os
import shutil
import sys

import pytest

from rre.canonical import canonicalize_graphs, deduplicate_graphs, verify_isomorphism_mapping
from rre.graph import Graph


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
    script = tmp_path / "labelg.py"
    script.write_text(
        "#!" + sys.executable + "\n"
        "import sys\n"
        "for line in sys.stdin.buffer:\n"
        "    sys.stdout.buffer.write(line)\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    graph = Graph.from_edges(4, [(0, 1), (1, 2)])
    representatives, matches = deduplicate_graphs(
        [graph, graph], executable=str(script), colour_policy="fixed"
    )
    assert representatives == [0]
    assert len(matches) == 1
    assert matches[0].candidate_index == 1
    assert verify_isomorphism_mapping(graph, graph, dict(matches[0].mapping))


def test_real_nauty_canonicalizes_relabelled_graphs_when_available():
    if shutil.which("labelg") is None:
        if os.environ.get("RRE_REQUIRE_LABELG") == "1":
            pytest.fail("the canonicalization CI job must install and expose real nauty labelg")
        pytest.skip("real nauty labelg is not installed in this workflow")
    first = Graph.from_edges(6, [(0, 1), (1, 2), (2, 3), (3, 4)])
    relabelled = Graph.from_edges(6, [(5, 3), (3, 1), (1, 4), (4, 2)])
    records = canonicalize_graphs([first, relabelled])
    assert records[0].canonical_graph6 == records[1].canonical_graph6
