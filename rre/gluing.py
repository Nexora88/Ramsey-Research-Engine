"""Small exact checks for the excess identity and edge-gluing operation.

This module reproduces two finite, independently testable ingredients from
Angeltveit–McKay (2026). It is not a reproduction of their large catalogues,
LP case split, or complete R(5,5)<=46 proof.
"""
from __future__ import annotations

from collections.abc import Iterator

from .graph import Graph
from .verify import verify_graph


def _induced_edge_count(graph: Graph, vertices: tuple[int, ...]) -> int:
    mask = sum(1 << vertex for vertex in vertices)
    return sum((graph.adjacency[v] & mask).bit_count() for v in vertices) // 2


def excess_identity(graph: Graph) -> dict[str, object]:
    """Evaluate the exact doubled-integer form of equation (1.2)."""
    n = graph.n
    terms: list[dict[str, int]] = []
    total_numerator = 0
    for vertex in range(n):
        neighbors = tuple(
            other for other in range(n)
            if other != vertex and graph.adjacency[vertex] & (1 << other)
        )
        non_neighbors = tuple(
            other for other in range(n)
            if other != vertex and not graph.adjacency[vertex] & (1 << other)
        )
        degree = len(neighbors)
        e_plus = _induced_edge_count(graph, neighbors)
        e_minus = _induced_edge_count(graph, non_neighbors)
        numerator = 2 * (e_minus - e_plus) - degree * (n - 2 * degree)
        total_numerator += numerator
        terms.append({
            "vertex": vertex,
            "degree": degree,
            "neighborhood_edges": e_plus,
            "dual_neighborhood_edges": e_minus,
            "doubled_excess_term": numerator,
        })
    return {
        "vertices": n,
        "terms": terms,
        "doubled_excess_sum": total_numerator,
        "identity_holds": total_numerator == 0,
        "identity": "sum_v (e(F-v)-e(F+v)-d(v)(n-2d(v))/2) = 0",
    }


def excess_lower_bound_from_exception_caps(
    vertices: int,
    neighborhood_exception_cap: int,
    dual_neighborhood_exception_cap: int,
    penalty_per_exception: int = 5,
) -> int:
    """Evaluate the paper's coarse excess bound n - 5(x+y).

    The caller must supply independently proved exception caps. This function
    checks only the arithmetic; it does not prove any gluing/census cap.
    """
    values = (
        vertices, neighborhood_exception_cap,
        dual_neighborhood_exception_cap, penalty_per_exception,
    )
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("all inputs must be non-negative integers")
    return vertices - penalty_per_exception * (
        neighborhood_exception_cap + dual_neighborhood_exception_cap
    )



def audit_pointed_overlap(
    left: Graph, right: Graph, overlap_size: int
) -> dict[str, object]:
    """Compare both pointed colours at every root of a labelled overlap.

    Only vertices in the declared overlap participate in each rooted record.
    Exclusive vertices are deliberately ignored: this audit checks that the
    two inputs describe the same coloured pointed data on their shared labels,
    not that their full neighbourhoods are equal.
    """
    if type(overlap_size) is not int or not 0 <= overlap_size <= min(left.n, right.n):
        raise ValueError("overlap_size must be within both graph orders")

    def records(graph: Graph) -> list[dict[str, object]]:
        result: list[dict[str, object]] = []
        for root in range(overlap_size):
            for color in ("red", "blue"):
                blue = color == "blue"
                neighbors = tuple(
                    vertex
                    for vertex in range(overlap_size)
                    if vertex != root
                    and bool(graph.adjacency[root] & (1 << vertex)) != blue
                )
                rows = []
                for vertex in neighbors:
                    row = 0
                    for index, other in enumerate(neighbors):
                        if vertex == other:
                            continue
                        edge_is_red = bool(graph.adjacency[vertex] & (1 << other))
                        if edge_is_red != blue:
                            row |= 1 << index
                    rows.append(row)
                result.append({
                    "root": root,
                    "color": color,
                    "neighbor_labels": neighbors,
                    "induced_rows": tuple(rows),
                })
        return result

    left_records = records(left)
    right_records = records(right)
    mismatches = [
        {
            "root": left_record["root"],
            "color": left_record["color"],
            "left": left_record,
            "right": right_record,
        }
        for left_record, right_record in zip(left_records, right_records)
        if left_record != right_record
    ]
    expected = 2 * overlap_size
    counts_complete = (
        len(left_records) == expected and len(right_records) == expected
    )
    all_match = counts_complete and not mismatches
    return {
        "expected_pointed_records": expected,
        "left_pointed_records": len(left_records),
        "right_pointed_records": len(right_records),
        "all_labelled_pointed_records_match": all_match,
        "coverage_complete_on_labelled_overlap": all_match,
        "mismatches": mismatches,
        "scope": (
            "Exact labelled red/blue rooted induced-neighbourhood records "
            "restricted to the declared common overlap; exclusive vertices "
            "are intentionally excluded."
        ),
    }

def enumerate_edge_gluings(
    left: Graph, right: Graph, overlap_size: int, *, max_free_edges: int = 16
) -> Iterator[Graph]:
    """Enumerate every valid two-colour gluing over a labelled common overlap.

    Vertices 0..overlap_size-1 are identified in both input graphs. All edges
    inside either input remain fixed. Every edge between left-exclusive and
    right-exclusive vertices is free and enumerated exhaustively.
    """
    if type(overlap_size) is not int or not 0 <= overlap_size <= min(left.n, right.n):
        raise ValueError("overlap_size must be within both graph orders")
    if type(max_free_edges) is not int or max_free_edges < 0:
        raise ValueError("max_free_edges must be non-negative")
    overlap_audit = audit_pointed_overlap(left, right, overlap_size)
    if not overlap_audit["coverage_complete_on_labelled_overlap"]:
        raise ValueError("labelled overlap colours must be identical and pointed coverage complete")

    shared_left = {
        (u, v) for u in range(overlap_size) for v in range(u + 1, overlap_size)
        if left.adjacency[u] & (1 << v)
    }
    shared_right = {
        (u, v) for u in range(overlap_size) for v in range(u + 1, overlap_size)
        if right.adjacency[u] & (1 << v)
    }
    if shared_left != shared_right:
        raise ValueError("the labelled overlap must have identical edge colours")
    left_only = tuple(range(overlap_size, left.n))
    right_only = tuple(range(overlap_size, right.n))
    free_pairs = tuple((u, left.n + v - overlap_size)
                       for u in left_only for v in right_only)
    if len(free_pairs) > max_free_edges:
        raise ValueError("gluing exceeds the configured exhaustive free-edge limit")

    fixed_edges = {tuple(edge) for edge in left.edges()}
    right_map = {
        vertex: vertex if vertex < overlap_size
        else left.n + vertex - overlap_size
        for vertex in range(right.n)
    }
    fixed_edges.update(
        tuple(sorted((right_map[u], right_map[v])))
        for u, v in right.edges()
    )
    for assignment in range(1 << len(free_pairs)):
        red_edges = set(fixed_edges)
        red_edges.update(
            edge for index, edge in enumerate(free_pairs)
            if assignment & (1 << index)
        )
        candidate = Graph.from_edges(
            left.n + right.n - overlap_size, red_edges
        )
        if verify_graph(candidate)["valid"]:
            yield candidate


def audit_edge_gluing_space(
    left: Graph, right: Graph, overlap_size: int, *, max_free_edges: int = 16
) -> dict[str, object]:
    """Evaluate and certify every assignment in one finite labelled gluing space.

    Unlike enumerate_edge_gluings(), this audit counts rejected assignments too.
    The transcript digest commits to each integer assignment index, its exact
    K5-verifier result, and (for valid outputs) the resulting graph digest.
    """
    import hashlib

    if type(overlap_size) is not int or not 0 <= overlap_size <= min(left.n, right.n):
        raise ValueError("overlap_size must be within both graph orders")
    if type(max_free_edges) is not int or max_free_edges < 0:
        raise ValueError("max_free_edges must be non-negative")
    overlap = audit_pointed_overlap(left, right, overlap_size)
    if not overlap["coverage_complete_on_labelled_overlap"]:
        raise ValueError("labelled overlap colours must be identical and pointed coverage complete")
    left_only = tuple(range(overlap_size, left.n))
    right_only = tuple(range(overlap_size, right.n))
    free_pairs = tuple((u, left.n + v - overlap_size)
                       for u in left_only for v in right_only)
    if len(free_pairs) > max_free_edges:
        raise ValueError("gluing exceeds the configured exhaustive free-edge limit")
    right_map = {
        vertex: vertex if vertex < overlap_size
        else left.n + vertex - overlap_size
        for vertex in range(right.n)
    }
    fixed_edges = {tuple(edge) for edge in left.edges()}
    fixed_edges.update(
        tuple(sorted((right_map[u], right_map[v])))
        for u, v in right.edges()
    )
    transcript = hashlib.sha256()
    valid_hashes = []
    valid_count = 0
    total = 1 << len(free_pairs)
    for assignment in range(total):
        red_edges = set(fixed_edges)
        red_edges.update(
            edge for index, edge in enumerate(free_pairs)
            if assignment & (1 << index)
        )
        candidate = Graph.from_edges(left.n + right.n - overlap_size, red_edges)
        valid = bool(verify_graph(candidate)["valid"])
        digest = candidate.digest() if valid else ""
        transcript.update(f"{assignment}:{int(valid)}:{digest}\\n".encode("ascii"))
        if valid:
            valid_count += 1
            valid_hashes.append(digest)
    report = {
        "schema": "rre.angeltveit-mckay-gluing-space-audit/v1",
        "overlap_size": overlap_size,
        "left_order": left.n,
        "right_order": right.n,
        "free_edge_count": len(free_pairs),
        "total_assignments": total,
        "assignments_evaluated": total,
        "valid_k5_free_gluings": valid_count,
        "rejected_assignments": total - valid_count,
        "valid_graph_sha256": sorted(valid_hashes),
        "assignment_transcript_sha256": transcript.hexdigest(),
        "coverage_complete": total == (1 << len(free_pairs)),
        "scope": "Every Boolean assignment to the complete labelled cross-edge block was independently K5-verified.",
    }
    report["certificate_sha256"] = hashlib.sha256(
        __import__("json").dumps(report, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return report
