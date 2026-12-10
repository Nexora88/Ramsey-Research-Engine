"""Pointed-neighbourhood records and explicit finite-catalogue coverage audits.

A record is a labelled rooted induced subgraph, not an isomorphism class.
The coverage checker proves completeness only relative to an explicitly
provided expected-signature universe; it never assumes a generated sample is
the complete universe of Ramsey-compatible pointed graphs.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from typing import Any

from .graph import Graph


def _induced_rows(graph: Graph, vertices: tuple[int, ...], *, blue: bool) -> tuple[int, ...]:
    full = (1 << graph.n) - 1
    rows = graph.adjacency if not blue else tuple(
        (~row) & full & ~(1 << v) for v, row in enumerate(graph.adjacency)
    )
    result = []
    for old_v in vertices:
        row = 0
        for new_u, old_u in enumerate(vertices):
            if rows[old_v] & (1 << old_u):
                row |= 1 << new_u
        result.append(row)
    return tuple(result)


def pointed_neighborhood_records(graph: Graph) -> list[dict[str, Any]]:
    """Return red- and blue-neighbourhood rooted records for every vertex."""
    records: list[dict[str, Any]] = []
    for root in range(graph.n):
        for color in ("red", "blue"):
            blue = color == "blue"
            neighbors = tuple(
                u for u in range(graph.n) if u != root
                and bool(graph.adjacency[root] & (1 << u)) != blue
            )
            rows = _induced_rows(graph, neighbors, blue=blue)
            degrees = [row.bit_count() for row in rows]
            edges = sum(degrees) // 2
            common = []
            for u in range(len(rows)):
                for v in range(u + 1, len(rows)):
                    common.append((rows[u] & rows[v]).bit_count())
            payload = {
                "root": root,
                "color": color,
                "neighbor_labels": list(neighbors),
                "order": len(neighbors),
                "induced_edges_of_pointed_color": edges,
                "degree_sequence_in_label_order": degrees,
                "pair_common_neighbor_counts_in_label_order": common,
            }
            encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
            records.append({
                **payload,
                "labelled_signature_sha256": hashlib.sha256(encoded).hexdigest(),
            })
    return records


def summarize_pointed_classes(graph: Graph) -> dict[str, Any]:
    """Group labelled pointed records by exact signature and report counts."""
    records = pointed_neighborhood_records(graph)
    counts = Counter(
        (record["color"], record["labelled_signature_sha256"])
        for record in records
    )
    classes = [
        {"color": color, "signature_sha256": signature, "multiplicity": count}
        for (color, signature), count in sorted(counts.items())
    ]
    return {
        "vertices": graph.n,
        "pointed_records": len(records),
        "labelled_class_count": len(classes),
        "classes": classes,
        "records": records,
        "scope": (
            "Exact labelled rooted-neighbourhood signatures. Different labels "
            "are kept distinct; equal hashes identify equal encoded records, "
            "not necessarily a full graph-isomorphism classification."
        ),
    }


def audit_pointed_catalog_coverage(
    expected_signatures: list[str], observed_signatures: list[str]
) -> dict[str, Any]:
    """Check exact set coverage and multiplicity against a declared universe."""
    if any(not isinstance(item, str) or len(item) != 64 for item in
           expected_signatures + observed_signatures):
        raise ValueError("all signatures must be 64-character SHA-256 hex strings")
    expected = set(expected_signatures)
    observed = set(observed_signatures)
    missing = sorted(expected - observed)
    unexpected = sorted(observed - expected)
    duplicates = sorted(
        signature for signature, count in Counter(observed_signatures).items()
        if count > 1
    )
    return {
        "expected_entries": len(expected_signatures),
        "expected_unique_classes": len(expected),
        "observed_entries": len(observed_signatures),
        "observed_unique_classes": len(observed),
        "missing_signatures": missing,
        "unexpected_signatures": unexpected,
        "duplicate_observations": duplicates,
        "coverage_complete_relative_to_declared_universe":
            not missing and not unexpected and not duplicates
            and len(expected_signatures) == len(expected),
        "scope": (
            "Completeness is relative only to the caller-supplied expected "
            "signature list. This function does not establish that the list "
            "contains every mathematically possible pointed neighbourhood."
        ),
    }
