"""Seeded, bounded 42-vertex mutation search with exact acceptance checks."""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

from .catalog_audit import complement_graph
from .graph import Graph
from .isomorphism import canonical_record
from .verify import verify_graph


@dataclass(frozen=True, slots=True)
class DiscoveryTrial:
    trial: int
    source_sha256: str
    seed: int
    flipped_edges: tuple[tuple[int, int], ...]
    candidate_sha256: str
    exact_valid: bool
    accepted: bool
    canonical_sha256: str | None
    reason: str


def _all_edges(n: int) -> list[tuple[int, int]]:
    return [(u, v) for u in range(n) for v in range(u + 1, n)]


def run_mutation_search(
    source_graphs: tuple[Graph, ...],
    output_dir: str | Path,
    *,
    trials: int = 1000,
    seed: int = 20261206,
    flips_per_trial: int = 2,
    allow_colour_swap: bool = True,
) -> dict[str, object]:
    """Try reproducible edge-flip mutations; exact verification gates storage.

    This deliberately simple baseline is a control experiment, not a claim of
    an efficient local-search method. A zero-yield run is scientifically valid.
    """
    if trials < 0 or flips_per_trial < 1:
        raise ValueError("trials must be non-negative and flips_per_trial positive")
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty set of 42-vertex graphs")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    known: dict[str, str] = {}
    for graph in source_graphs:
        for orientation in (graph, complement_graph(graph)):
            known[canonical_record(
                orientation, allow_colour_swap=allow_colour_swap
            ).certificate_sha256] = orientation.digest()
    candidates = root / "candidates.graph6"
    records_path = root / "trials.jsonl"
    candidates.write_bytes(b"")
    accepted_graph6: list[str] = []
    trial_records: list[dict[str, object]] = []
    edge_pool = _all_edges(42)
    for trial in range(1, trials + 1):
        source_index = rng.randrange(len(source_graphs))
        source = source_graphs[source_index]
        flips = tuple(sorted(rng.sample(edge_pool, flips_per_trial)))
        red_edges = set(map(tuple, source.edges()))
        for edge in flips:
            if edge in red_edges:
                red_edges.remove(edge)
            else:
                red_edges.add(edge)
        candidate = Graph.from_edges(42, sorted(red_edges))
        check = verify_graph(candidate)
        canonical_hash: str | None = None
        accepted = False
        reason = "monochromatic-K5"
        if check["valid"]:
            canonical = canonical_record(
                candidate, allow_colour_swap=allow_colour_swap
            )
            canonical_hash = canonical.certificate_sha256
            if canonical_hash not in known:
                known[canonical_hash] = candidate.digest()
                accepted = True
                reason = "new-canonical-class"
                from .catalog_audit import encode_graph6
                accepted_graph6.append(encode_graph6(candidate).decode("ascii"))
            else:
                reason = "isomorphic-to-known"
        trial_record = DiscoveryTrial(
            trial=trial, source_sha256=source.digest(), seed=seed,
            flipped_edges=flips, candidate_sha256=candidate.digest(),
            exact_valid=bool(check["valid"]), accepted=accepted,
            canonical_sha256=canonical_hash, reason=reason,
        )
        trial_records.append(asdict(trial_record))
    if accepted_graph6:
        candidates.write_text("\n".join(accepted_graph6) + "\n", encoding="ascii")
    records_path.write_text(
        "".join(json.dumps(record, sort_keys=True) + "\n" for record in trial_records),
        encoding="utf-8",
    )
    summary = {
        "schema": "rre.mckay42-mutation-search/v1",
        "seed": seed, "trials": trials, "flips_per_trial": flips_per_trial,
        "source_graphs": len(source_graphs), "accepted_new_isomorphism_classes": len(accepted_graph6),
        "candidate_file": candidates.name, "trial_log": records_path.name,
        "trial_log_sha256": hashlib.sha256(records_path.read_bytes()).hexdigest(),
        "scope_note": "Bounded mutation experiment only; zero yield does not imply catalogue completeness.",
    }
    (root / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary
