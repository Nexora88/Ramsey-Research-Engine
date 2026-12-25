"""Tests for the independent K42-to-K43 candidate verification path."""
from __future__ import annotations

import pytest

from rre.extension import build_extension_cnf
from rre.graph import Graph
from scripts.run_novel_k42_extension_campaign import verify_extension_model


def test_sat_model_reconstructs_and_independently_verifies_k43() -> None:
    # Four old vertices form a blue K4. The new vertex must connect red to all
    # four, yielding a valid five-vertex colouring with no monochromatic K5.
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    extended = verify_extension_model(core, formula, [1, 2, 3, 4])
    assert extended.n == 5
    assert extended.edge_count == 4


def test_sat_model_rejects_assignment_that_violates_extension_cnf() -> None:
    core = Graph.from_edges(4, [])
    formula = build_extension_cnf(core)
    with pytest.raises(RuntimeError, match="does not satisfy"):
        verify_extension_model(core, formula, [-1, -2, -3, -4])
