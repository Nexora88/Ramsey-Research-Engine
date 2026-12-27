"""Comparable, multi-start energy-landscape experiments for two-colour Ramsey graphs.

This is a bounded diagnostic search, not an exhaustive neighbourhood proof.
Every energy is the exact number of monochromatic K5s, independently counted
in pure Python. Proposal families share the same starts and trial budgets.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from .graph import Graph
from .k42_moves import (
    apply_kempe_cycle_switch,
    apply_multi_edge_perturbation,
    sample_alternating_cycle,
)


def monochromatic_k5_energy(graph: Graph) -> int:
    """Count every red and blue K5 exactly (not merely the first witness)."""
    if graph.n < 5:
        return 0
    full_mask = (1 << graph.n) - 1
    red_rows = graph.adjacency
    blue_rows = tuple(
        full_mask ^ row ^ (1 << vertex)
        for vertex, row in enumerate(red_rows)
    )
    total = 0
    # Count each monochromatic K5 once from its four smallest vertices.
    # Bitset intersections replace a full scan over all 5-subsets.
    for a, b, c, d in itertools.combinations(range(graph.n), 4):
        red_clique = (
            (red_rows[a] & (1 << b))
            and (red_rows[a] & (1 << c))
            and (red_rows[a] & (1 << d))
            and (red_rows[b] & (1 << c))
            and (red_rows[b] & (1 << d))
            and (red_rows[c] & (1 << d))
        )
        blue_clique = (
            (blue_rows[a] & (1 << b))
            and (blue_rows[a] & (1 << c))
            and (blue_rows[a] & (1 << d))
            and (blue_rows[b] & (1 << c))
            and (blue_rows[b] & (1 << d))
            and (blue_rows[c] & (1 << d))
        )
        greater_mask = full_mask ^ ((1 << (d + 1)) - 1)
        if red_clique:
            total += (red_rows[a] & red_rows[b] & red_rows[c] & red_rows[d]
                      & greater_mask).bit_count()
        if blue_clique:
            total += (blue_rows[a] & blue_rows[b] & blue_rows[c] & blue_rows[d]
                      & greater_mask).bit_count()
    return total


def _proposal(graph: Graph, family: str, rng: random.Random) -> Graph | None:
    if family in {"four-cycle", "kempe-cycle"}:
        lengths = (4,) if family == "four-cycle" else (4, 6, 8)
        length = rng.choice(lengths)
        # Sample a genuinely alternating cycle. Random vertex permutations
        # almost always fail the colour-alternation constraint and silently
        # starve the move family of valid proposals.
        cycle = sample_alternating_cycle(graph, length, rng, attempts=128)
        if cycle is None:
            return None
        return apply_kempe_cycle_switch(graph, cycle)
    if family == "multi-edge":
        count = min(rng.randint(1, 4), graph.n * (graph.n - 1) // 2)
        pairs = list(itertools.combinations(range(graph.n), 2))
        return apply_multi_edge_perturbation(graph, rng.sample(pairs, count))
    raise ValueError(f"unknown move family: {family}")


def run_energy_landscape_campaign(
    source_graphs: tuple[Graph, ...],
    output_dir: str | Path,
    *,
    starts: int = 4,
    proposals_per_start: int = 100,
    local_probe_trials: int = 24,
    escape_steps: int = 64,
    perturbation_edges: int = 3,
    seed: int = 20261226,
) -> dict[str, Any]:
    """Compare move families on identical reproducible perturbed K42 starts.

    A sampled local minimum means no lower-energy state was found among the
    configured random probes; it is not a proof of a true graph-neighbourhood
    minimum. Escape success means a strictly lower energy was reached within
    the fixed random-walk budget from such a sampled minimum.
    """
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty collection of K42 graphs")
    if any(type(value) is not int or value < 1 for value in
           (starts, proposals_per_start, local_probe_trials, escape_steps, perturbation_edges)):
        raise ValueError("all campaign budgets must be positive integers")
    from .verify import verify_graph
    for graph in source_graphs:
        if not verify_graph(graph)["valid"]:
            raise ValueError("every source must pass exact K5-free verification")

    families = ("four-cycle", "kempe-cycle", "multi-edge")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    edge_pool = tuple(itertools.combinations(range(42), 2))
    start_records: list[dict[str, Any]] = []
    family_records: dict[str, list[dict[str, Any]]] = {family: [] for family in families}

    for start_index in range(starts):
        source_index = rng.randrange(len(source_graphs))
        source = source_graphs[source_index]
        perturbation = rng.sample(edge_pool, min(perturbation_edges, len(edge_pool)))
        common_start = apply_multi_edge_perturbation(source, perturbation)
        start_energy = monochromatic_k5_energy(common_start)
        start_seed = seed + 1_000_003 * (start_index + 1)
        start_records.append({
            "start": start_index,
            "source_index": source_index,
            "source_sha256": source.digest(),
            "perturbation_edges": [list(edge) for edge in perturbation],
            "start_sha256": common_start.digest(),
            "start_energy": start_energy,
            "seed": start_seed,
        })

        for family_index, family in enumerate(families):
            local_rng = random.Random(start_seed + 10_007 * (family_index + 1))
            current = common_start
            current_energy = start_energy
            best_energy = start_energy
            energy_samples: list[int] = [start_energy]
            accepted = 0
            valid_proposals = 0
            neutral_or_uphill = 0
            for step in range(proposals_per_start):
                # Start hot enough to cross the observed multi-K5 energy gaps,
                # then cool deterministically to a greedy terminal phase.
                temperature = max(
                    1.0,
                    16.0 * (1.0 - step / max(1, proposals_per_start)),
                )
                candidate = _proposal(current, family, local_rng)
                if candidate is None:
                    continue
                valid_proposals += 1
                energy = monochromatic_k5_energy(candidate)
                energy_samples.append(energy)
                best_energy = min(best_energy, energy)
                delta = energy - current_energy
                if delta <= 0 or local_rng.random() < pow(2.718281828, -delta / temperature):
                    current, current_energy = candidate, energy
                    accepted += 1
                    if delta > 0:
                        neutral_or_uphill += 1

            # Probe a fixed random neighbourhood at the terminal state.
            probe_energies: list[int] = []
            for _ in range(local_probe_trials):
                probe = _proposal(current, family, local_rng)
                if probe is not None:
                    probe_energies.append(monochromatic_k5_energy(probe))
            sampled_local_minimum = bool(probe_energies) and min(probe_energies) >= current_energy

            # From a sampled local minimum, permit neutral/uphill moves and
            # check whether the walk reaches a strictly lower energy.
            escape_success = False
            escape_best = current_energy
            escape_state = current
            if sampled_local_minimum:
                walk_state, walk_energy = current, current_energy
                for _ in range(escape_steps):
                    proposal = _proposal(walk_state, family, local_rng)
                    if proposal is None:
                        continue
                    proposal_energy = monochromatic_k5_energy(proposal)
                    if proposal_energy < current_energy:
                        escape_success = True
                        escape_best = proposal_energy
                        break
                    if proposal_energy <= walk_energy + 1:
                        walk_state, walk_energy = proposal, proposal_energy
                        if walk_energy < escape_best:
                            escape_best, escape_state = walk_energy, walk_state

            counts = Counter(energy_samples)
            family_records[family].append({
                "start": start_index,
                "start_sha256": common_start.digest(),
                "start_energy": start_energy,
                "seed": start_seed + 10_007 * (family_index + 1),
                "proposals_requested": proposals_per_start,
                "valid_proposals": valid_proposals,
                "accepted_moves": accepted,
                "accepted_uphill_moves": neutral_or_uphill,
                "terminal_energy": current_energy,
                "best_energy": best_energy,
                "energy_min": min(energy_samples),
                "energy_max": max(energy_samples),
                "energy_mean": sum(energy_samples) / len(energy_samples),
                "energy_histogram": {str(k): counts[k] for k in sorted(counts)},
                "sampled_local_minimum": sampled_local_minimum,
                "local_probe_count": len(probe_energies),
                "local_probe_min_energy": min(probe_energies) if probe_energies else None,
                "escape_steps": escape_steps if sampled_local_minimum else 0,
                "escape_success": escape_success,
                "escape_best_energy": escape_best,
                "escape_terminal_sha256": escape_state.digest(),
            })

    summary: dict[str, Any] = {
        "schema": "rre.k42-energy-landscape/v1",
        "seed": seed,
        "starts": starts,
        "proposals_per_start": proposals_per_start,
        "local_probe_trials": local_probe_trials,
        "escape_steps": escape_steps,
        "families": {},
        "start_manifest": start_records,
        "scope": (
            "Randomized bounded comparison on shared perturbed starts. Sampled local minima "
            "are not exhaustive neighbourhood minima; escape rates are budget-dependent. "
            "No result establishes catalogue completeness or K43 impossibility."
        ),
    }
    for family, records in family_records.items():
        energies = [record["best_energy"] for record in records]
        summary["families"][family] = {
            "runs": len(records),
            "best_energy_distribution": dict(sorted(Counter(energies).items())),
            "valid_proposals": sum(r["valid_proposals"] for r in records),
            "proposals_requested": sum(r["proposals_requested"] for r in records),
            "accepted_moves": sum(r["accepted_moves"] for r in records),
            "proposal_success_rate": (
                sum(r["valid_proposals"] for r in records)
                / max(1, sum(r["proposals_requested"] for r in records))
            ),
            "acceptance_rate": (
                sum(r["accepted_moves"] for r in records)
                / max(1, sum(r["valid_proposals"] for r in records))
            ),
            "sampled_local_minima": sum(bool(r["sampled_local_minimum"]) for r in records),
            "escape_attempts": sum(bool(r["sampled_local_minimum"]) for r in records),
            "escape_successes": sum(bool(r["escape_success"]) for r in records),
            "records": records,
        }

    payload = json.dumps(summary, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    (root / "energy_landscape.json").write_bytes(payload)
    (root / "energy_landscape.sha256").write_text(
        hashlib.sha256(payload).hexdigest() + "  energy_landscape.json\n",
        encoding="ascii",
    )
    return summary
