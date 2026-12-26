"""Shared result interface for pointed-neighbourhood and edge-gluing experiments.

The adapters intentionally expose different coverage semantics: a pointed
neighbourhood decomposition covers the 2n rooted colour-neighbourhood records;
an edge gluing exhausts assignments only to the declared free cross-edges.
These are not interchangeable completeness claims.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from .gluing import audit_pointed_overlap, enumerate_edge_gluings
from .graph import Graph


@dataclass(frozen=True, slots=True)
class DecompositionReport:
    method: str
    input_sha256: tuple[str, ...]
    pieces_or_assignments: int
    valid_candidates: int
    coverage_complete: bool
    coverage_scope: str
    candidate_sha256: tuple[str, ...]


def pointed_neighbourhood_pieces(graph: Graph) -> tuple[dict[str, Any], ...]:
    """Return both colour-neighbourhood induced subgraphs at every root."""
    pieces: list[dict[str, Any]] = []
    for root in range(graph.n):
        for colour in ("red", "blue"):
            blue = colour == "blue"
            vertices = tuple(
                other for other in range(graph.n)
                if other != root
                and bool(graph.adjacency[root] & (1 << other)) != blue
            )
            rows = []
            for vertex in vertices:
                rows.append(tuple(
                    other for other in vertices
                    if other != vertex
                    and bool(graph.adjacency[vertex] & (1 << other)) != blue
                ))
            pieces.append({
                "root": root,
                "colour": colour,
                "vertices": vertices,
                "adjacency": tuple(rows),
            })
    return tuple(pieces)


def audit_pointed_neighbourhood_pieces(
    graph: Graph, pieces: tuple[dict[str, Any], ...],
) -> dict[str, Any]:
    """Recompute and compare all rooted red/blue neighbourhood pieces."""
    expected = pointed_neighbourhood_pieces(graph)
    keyed = {(piece["root"], piece["colour"]): piece for piece in pieces}
    expected_keys = {(piece["root"], piece["colour"]) for piece in expected}
    actual_keys = set(keyed)
    missing = sorted(expected_keys - actual_keys)
    extra = sorted(actual_keys - expected_keys)
    mismatches = [
        key for key in sorted(expected_keys & actual_keys)
        if keyed[key] != next(
            piece for piece in expected
            if (piece["root"], piece["colour"]) == key
        )
    ]
    return {
        "expected_piece_count": 2 * graph.n,
        "actual_piece_count": len(pieces),
        "missing": missing,
        "extra": extra,
        "mismatches": mismatches,
        "coverage_complete": not missing and not extra and not mismatches
            and len(pieces) == len(expected),
    }


def compare_decomposition_methods(
    pointed_graph: Graph,
    left: Graph,
    right: Graph,
    overlap_size: int,
    *,
    max_free_edges: int = 16,
) -> dict[str, Any]:
    """Run the pointed-piece audit and bounded edge-gluing enumerator together."""
    pieces = pointed_neighbourhood_pieces(pointed_graph)
    pointed_audit = audit_pointed_neighbourhood_pieces(pointed_graph, pieces)
    overlap_audit = audit_pointed_overlap(left, right, overlap_size)
    candidates = list(enumerate_edge_gluings(
        left, right, overlap_size, max_free_edges=max_free_edges,
    ))
    free_edges = (left.n - overlap_size) * (right.n - overlap_size)
    pointed_report = DecompositionReport(
        method="pointed-two-colour-neighbourhood",
        input_sha256=(pointed_graph.digest(),),
        pieces_or_assignments=len(pieces),
        valid_candidates=0,
        coverage_complete=bool(pointed_audit["coverage_complete"]),
        coverage_scope="All 2n rooted red/blue neighbourhood pieces of this labelled graph.",
        candidate_sha256=(),
    )
    gluing_report = DecompositionReport(
        method="Angeltveit-McKay-style-edge-gluing",
        input_sha256=(left.digest(), right.digest()),
        pieces_or_assignments=1 << free_edges,
        valid_candidates=len(candidates),
        coverage_complete=bool(overlap_audit["coverage_complete_on_labelled_overlap"]),
        coverage_scope=(
            f"All {free_edges} free cross-edges over this declared labelled overlap; "
            "not a global catalogue or proof-completeness claim."
        ),
        candidate_sha256=tuple(sorted(graph.digest() for graph in candidates)),
    )
    payload = {
        "schema": "rre.decomposition-comparison/v1",
        "pointed": {
            "method": pointed_report.method,
            "input_sha256": pointed_report.input_sha256,
            "pieces_or_assignments": pointed_report.pieces_or_assignments,
            "valid_candidates": pointed_report.valid_candidates,
            "coverage_complete": pointed_report.coverage_complete,
            "coverage_scope": pointed_report.coverage_scope,
            "candidate_sha256": pointed_report.candidate_sha256,
            "audit": pointed_audit,
        },
        "edge_gluing": {
            "method": gluing_report.method,
            "input_sha256": gluing_report.input_sha256,
            "pieces_or_assignments": gluing_report.pieces_or_assignments,
            "valid_candidates": gluing_report.valid_candidates,
            "coverage_complete": gluing_report.coverage_complete,
            "coverage_scope": gluing_report.coverage_scope,
            "candidate_sha256": gluing_report.candidate_sha256,
            "overlap_audit": overlap_audit,
        },
        "interpretation": (
            "The methods expose different finite objects and completeness domains. "
            "Compare their coverage audits and candidate yields only on explicitly "
            "matched toy instances; do not infer equivalence or global completeness."
        ),
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=list).encode("utf-8")
    ).hexdigest()
    return payload


def compare_gauthier_split_with_edge_gluing(
    blue_neighborhood: Graph,
    red_neighborhood: Graph,
    *,
    max_transverse_variables: int = 20,
) -> dict[str, Any]:
    """Cross-check Gauthier split CNF against the independent edge gluer.

    On bounded toy pairs, both adapters enumerate the same Boolean space of
    transverse edges. The split-vertex side constraints are checked separately
    by the Gauthier adapter; they guarantee that adding the splitting vertex
    cannot create a monochromatic K5. This is an implementation-equivalence
    test on the supplied pair, not a completeness claim over all R(4,5) and
    R(5,4) neighbourhoods.
    """
    from itertools import product

    from .gauthier import build_transverse_gluing_cnf

    formula = build_transverse_gluing_cnf(blue_neighborhood, red_neighborhood)
    if formula.variable_count > max_transverse_variables:
        raise ValueError("toy cross-check exceeds max_transverse_variables")

    def satisfies(assignment: tuple[bool, ...]) -> bool:
        return all(
            any(assignment[abs(literal) - 1] == (literal > 0) for literal in clause)
            for clause in formula.clauses
        )

    cnf_candidates: set[str] = set()
    for assignment in product((False, True), repeat=formula.variable_count):
        if not satisfies(assignment):
            continue
        red_edges = [tuple(edge) for edge in blue_neighborhood.edges()]
        red_edges.extend(
            (blue_neighborhood.n + u, blue_neighborhood.n + v)
            for u, v in red_neighborhood.edges()
        )
        # Formula variable endpoints are already in the combined
        # left/right vertex coordinate system; do not offset the right
        # endpoint a second time.
        red_edges.extend(
            (u, v)
            for index, (u, v) in enumerate(formula.variables)
            if assignment[index]
        )
        cnf_candidates.add(
            Graph.from_edges(blue_neighborhood.n + red_neighborhood.n, red_edges).digest()
        )

    gluing_candidates = {
        candidate.digest()
        for candidate in enumerate_edge_gluings(
            blue_neighborhood,
            red_neighborhood,
            0,
            max_free_edges=max_transverse_variables,
        )
    }
    report = {
        "schema": "rre.gauthier-edge-gluing-crosscheck/v1",
        "blue_side_sha256": blue_neighborhood.digest(),
        "red_side_sha256": red_neighborhood.digest(),
        "transverse_variables": formula.variable_count,
        "total_assignments": 1 << formula.variable_count,
        "gauthier_cnf_valid_completions": len(cnf_candidates),
        "edge_gluing_valid_completions": len(gluing_candidates),
        "same_valid_completion_set": cnf_candidates == gluing_candidates,
        "gauthier_only_sha256": sorted(cnf_candidates - gluing_candidates),
        "edge_gluing_only_sha256": sorted(gluing_candidates - cnf_candidates),
        "coverage_scope": (
            "Exhaustive transverse assignments for this exact labelled pair only; "
            "does not enumerate the full R(4,5) x R(5,4) split domain."
        ),
    }
    report["result_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return report
