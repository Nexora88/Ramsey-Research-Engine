"""Bounded multi-cycle alternating edge-colour switch discovery.

The operation is an explicitly defined degree-preserving alternating-cycle
interchange. It is Kempe-inspired but is not claimed to be the classical
vertex-colour Kempe-chain operation.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path
from typing import Any

from rre.canonical import canonicalize_graphs
from rre.graph import Graph
from rre.graph6 import decode_graph6_catalog
from rre.verify import find_monochromatic_k5

EXPECTED_CATALOG_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"


def alternating_cycles(graph: Graph) -> list[tuple[tuple[int, int], ...]]:
    """Enumerate 4-cycles whose four edge colours alternate red/blue."""
    cycles: list[tuple[tuple[int, int], ...]] = []
    for a, b, c, d in itertools.combinations(range(graph.n), 4):
        candidates = (
            ((a, b), (b, c), (c, d), (d, a)),
            ((a, b), (b, d), (d, c), (c, a)),
            ((a, c), (c, b), (b, d), (d, a)),
        )
        for cycle in candidates:
            colours = tuple(
                bool(graph.adjacency[u] & (1 << v))
                for u, v in cycle
            )
            if colours in ((True, False, True, False), (False, True, False, True)):
                cycles.append(tuple(tuple(sorted(edge)) for edge in cycle))
    return cycles


def switch_cycles(graph: Graph, cycles: tuple[tuple[tuple[int, int], ...], ...]) -> Graph:
    """Swap red/blue on a set of pairwise vertex-disjoint alternating cycles."""
    used_vertices: set[int] = set()
    toggled: set[tuple[int, int]] = set()
    for cycle in cycles:
        vertices = {vertex for edge in cycle for vertex in edge}
        normalized = tuple(tuple(sorted(edge)) for edge in cycle)
        if len(vertices) != 4 or len(set(normalized)) != 4 or used_vertices & vertices:
            raise ValueError("switch cycles must be simple and vertex-disjoint")
        degree_in_cycle = {vertex: 0 for vertex in vertices}
        for u, v in normalized:
            if u == v or not (0 <= u < graph.n and 0 <= v < graph.n):
                raise ValueError("switch cycle contains an invalid edge")
            degree_in_cycle[u] += 1
            degree_in_cycle[v] += 1
        if any(degree != 2 for degree in degree_in_cycle.values()):
            raise ValueError("each switch must be a simple 4-cycle")
        colours = tuple(bool(graph.adjacency[u] & (1 << v)) for u, v in normalized)
        if colours not in ((True, False, True, False), (False, True, False, True)):
            raise ValueError("each switch cycle must alternate red and blue")
        used_vertices.update(vertices)
        toggled.update(normalized)
    if not toggled:
        raise ValueError("at least one alternating cycle is required")
    red_edges = {
        (u, v) for u in range(graph.n) for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    red_edges.symmetric_difference_update(toggled)
    return Graph.from_edges(graph.n, red_edges)


def red_degrees(graph: Graph) -> tuple[int, ...]:
    return tuple(row.bit_count() for row in graph.adjacency)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", default="data/mckay_r55_42some.graph6")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-sources", type=int, default=10)
    parser.add_argument("--cycles-per-source", type=int, default=500)
    parser.add_argument("--pair-attempts-per-source", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42_2026)
    parser.add_argument("--labelg", default="labelg")
    args = parser.parse_args()

    raw = Path(args.catalog).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_CATALOG_SHA256:
        raise SystemExit(f"catalog SHA-256 mismatch: {digest}")
    sources = decode_graph6_catalog(raw)
    if len(sources) != 328:
        raise SystemExit(f"expected 328 source graphs, got {len(sources)}")
    sources = sources[:args.max_sources]

    accepted: list[Graph] = []
    rows: list[dict[str, Any]] = []
    for source_index, source in enumerate(sources):
        witness = find_monochromatic_k5(source)
        if witness is not None:
            raise SystemExit(f"invalid source {source_index}: {witness}")
        cycles = alternating_cycles(source)
        rng = random.Random(args.seed + source_index * 1_000_003)
        if len(cycles) > args.cycles_per_source:
            cycles = sorted(rng.sample(cycles, args.cycles_per_source))
        single_candidates = [(cycle,) for cycle in cycles]
        pair_candidates: list[tuple[tuple[tuple[int, int], ...], ...]] = []
        if len(cycles) > 1:
            for _ in range(args.pair_attempts_per_source):
                first, second = rng.sample(cycles, 2)
                vertices_first = {v for edge in first for v in edge}
                vertices_second = {v for edge in second for v in edge}
                if not vertices_first & vertices_second:
                    pair_candidates.append((first, second))
        candidates = single_candidates + pair_candidates
        seen: set[str] = set()
        valid_count = 0
        invalid_count = 0
        for candidate_cycles in candidates:
            transformed = switch_cycles(source, candidate_cycles)
            if red_degrees(transformed) != red_degrees(source):
                raise RuntimeError("alternating-cycle switch changed a red degree")
            if transformed.edge_count != source.edge_count:
                raise RuntimeError("alternating-cycle switch changed red edge count")
            key = transformed.digest()
            if key in seen:
                continue
            seen.add(key)
            k5 = find_monochromatic_k5(transformed)
            if k5 is None:
                valid_count += 1
                accepted.append(transformed)
                rows.append({
                    "source_index": source_index,
                    "source_sha256": source.digest(),
                    "transformation": "multi-cycle-alternating-edge-interchange",
                    "cycles": [[[u, v] for u, v in cycle] for cycle in candidate_cycles],
                    "candidate_sha256": key,
                    "k5_validation": "passed",
                    "red_degree_invariant": "passed",
                })
            else:
                invalid_count += 1
        print(json.dumps({
            "source_index": source_index,
            "source_sha256": source.digest(),
            "alternating_cycles_sampled": len(cycles),
            "unique_candidates": len(seen),
            "valid_candidates": valid_count,
            "k5_rejected": invalid_count,
        }))

    canonical_unique = 0
    canonical_rows: list[dict[str, Any]] = []
    if accepted:
        records = canonicalize_graphs(accepted, executable=args.labelg, colour_policy="swap")
        canonical_set: set[str] = set()
        for row, record in zip(rows, records, strict=True):
            canonical_set.add(record.canonical_graph6)
            canonical_rows.append({
                **row,
                "canonical_graph6": record.canonical_graph6,
                "canonical_sha256": record.canonical_sha256,
                "canonicalizer_isomorphism_validation": "passed",
            })
        canonical_unique = len(canonical_set)

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": 1,
        "operation": "bounded-multi-cycle-alternating-edge-interchange",
        "catalog_sha256": digest,
        "sources_examined": len(sources),
        "seed": args.seed,
        "cycles_per_source_cap": args.cycles_per_source,
        "pair_attempts_per_source": args.pair_attempts_per_source,
        "valid_candidates": len(accepted),
        "canonical_isomorphism_classes_colour_swap": canonical_unique,
        "unique_canonical_outputs": canonical_unique,
        "candidate_records": canonical_rows,
        "scope": (
            "Bounded 4-cycle alternating edge-colour interchanges over the first "
            "recorded source cores. This is a Kempe-inspired edge switch, not a "
            "classical vertex-colour Kempe-chain theorem or exhaustive switch census."
        ),
    }
    encoded = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    (output / "multi-switch-report.json").write_bytes(encoded)
    (output / "multi-switch-report.sha256").write_text(
        hashlib.sha256(encoded).hexdigest() + "  multi-switch-report.json\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
