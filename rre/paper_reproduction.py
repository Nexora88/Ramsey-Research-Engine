"""Independent checks for published R(4,5,n) high-edge census data.

Census counts are transcribed from Angeltveit--McKay (2026), Sections 3.1--3.4.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Any

from .canonical import canonicalize_graphs
from .graph import Graph

PAPER_CENSUS_COUNTS: dict[int, dict[int, int]] = {
    21: {107: 31},
    22: {114: 133, 113: 30_976},
    23: {122: 2, 121: 119, 120: 7_800, 119: 332_778},
    24: {132: 2, 131: 3, 130: 32, 129: 147, 128: 843, 127: 3_401},
}
PAPER_DOI = "10.1002/jgt.70029"


def r55_degree_bounds(order: int, r45_number: int = 25) -> tuple[int, int]:
    """Necessary red-degree interval implied by R(4,5)=R(5,4)=25."""
    if type(order) is not int or order < 5:
        raise ValueError("order must be an integer >= 5")
    if type(r45_number) is not int or r45_number < 5:
        raise ValueError("r45_number must be an integer >= 5")
    return max(0, order - r45_number), min(order - 1, r45_number - 1)


def _has_clique(graph: Graph, size: int, *, complement: bool = False) -> bool:
    full = (1 << graph.n) - 1
    rows = tuple(
        ((~row) & full & ~(1 << vertex)) if complement else row
        for vertex, row in enumerate(graph.adjacency)
    )

    def visit(chosen: int, candidates: int) -> bool:
        if chosen == size:
            return True
        if candidates.bit_count() < size - chosen:
            return False
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            vertex = bit.bit_length() - 1
            if visit(chosen + 1, candidates & rows[vertex]):
                return True
        return False

    return visit(0, full)


def is_r45_graph(graph: Graph) -> bool:
    """R(4,5,n): no red K4 and no blue K5."""
    return not _has_clique(graph, 4) and not _has_clique(graph, 5, complement=True)


def audit_r45_census(
    graphs: Iterable[Graph],
    *,
    order: int,
    labelg: str = "labelg",
    batch_size: int = 256,
) -> dict[str, Any]:
    """Verify and canonical-deduplicate a supplied high-edge R(4,5,n) catalogue."""
    if order not in PAPER_CENSUS_COUNTS:
        raise ValueError("supported paper census orders are 21, 22, 23, and 24")
    if type(batch_size) is not int or batch_size < 1:
        raise ValueError("batch_size must be positive")
    observed: Counter[int] = Counter()
    seen: set[str] = set()
    raw_count = 0
    invalid_count = 0
    pending: list[Graph] = []

    def flush() -> None:
        nonlocal invalid_count
        if not pending:
            return
        valid = [graph for graph in pending if is_r45_graph(graph)]
        invalid_count += len(pending) - len(valid)
        if valid:
            records = canonicalize_graphs(
                valid, executable=labelg, colour_policy="fixed"
            )
            for graph, record in zip(valid, records, strict=True):
                if record.canonical_sha256 in seen:
                    continue
                seen.add(record.canonical_sha256)
                observed[graph.edge_count] += 1
        pending.clear()

    for graph in graphs:
        raw_count += 1
        if graph.n != order:
            raise ValueError(f"input graph order {graph.n} does not match requested {order}")
        pending.append(graph)
        if len(pending) >= batch_size:
            flush()
    flush()

    expected = PAPER_CENSUS_COUNTS[order]
    threshold = min(expected)
    relevant_observed = {
        edges: count for edges, count in sorted(observed.items(), reverse=True)
        if edges >= threshold
    }
    for edges in expected:
        relevant_observed.setdefault(edges, 0)
    return {
        "paper_doi": PAPER_DOI,
        "order": order,
        "raw_graphs": raw_count,
        "invalid_r45_graphs": invalid_count,
        "canonical_graphs": len(seen),
        "expected_high_edge_counts": expected,
        "observed_high_edge_counts": relevant_observed,
        "match": invalid_count == 0 and relevant_observed == expected,
        "scope": "only supplied input catalogue; no completeness claim beyond it",
    }
