"""Deterministic SAT-feedback-aware simulated-annealing candidate generator.

The feedback input must be explicit edge weights exported by an instrumented SAT
run (for example, variables recurring in conflicts). It is deliberately not
called an UNSAT core: Glucose4 conflict statistics do not imply an assumption
core. Every candidate is checked by the independent RRE graph verifier.
"""
from __future__ import annotations

import math
import random
from itertools import combinations
from collections import Counter
from typing import Iterable

from rre.edge_perturbation import apply_edge_flips, monochromatic_k5s
from rre.graph import Graph
from rre.verify import verify_graph


def guided_anneal(
    seed_graph: Graph,
    *,
    steps: int = 20_000,
    initial_temperature: float = 3.0,
    cooling: float = 0.9995,
    random_seed: int = 1,
    sat_feedback: Iterable[tuple[tuple[int, int], float]] = (),
) -> dict[str, object]:
    """Search by K5-violation edge support plus optional measured SAT feedback."""
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    if initial_temperature <= 0 or not 0 < cooling <= 1:
        raise ValueError("temperature must be positive and cooling in (0, 1]")
    rng = random.Random(random_seed)
    feedback = Counter()
    for edge, weight in sat_feedback:
        u, v = sorted(edge)
        if u == v or not (0 <= u < seed_graph.n and 0 <= v < seed_graph.n):
            raise ValueError("SAT feedback edge is outside the graph")
        if weight < 0:
            raise ValueError("SAT feedback weights must be nonnegative")
        feedback[(u, v)] += float(weight)

    current = seed_graph
    current_flips: set[tuple[int, int]] = set()
    best = current
    best_flips: set[tuple[int, int]] = set()
    best_energy = len(monochromatic_k5s(best))
    current_energy = best_energy
    temperature = initial_temperature
    accepted = 0
    trace: list[dict[str, float | int]] = []

    for step in range(steps):
        violations = monochromatic_k5s(current)
        support = Counter(edge for _, vertices in violations
                          for edge in combinations(vertices, 2))
        for edge, weight in feedback.items():
            support[edge] += weight
        if not support:
            break
        edges = list(support)
        weights = [float(support[edge]) for edge in edges]
        edge = rng.choices(edges, weights=weights, k=1)[0]
        candidate = apply_edge_flips(current, [edge])
        candidate_energy = len(monochromatic_k5s(candidate))
        delta = candidate_energy - current_energy
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current = candidate
            current_energy = candidate_energy
            if edge in current_flips:
                current_flips.remove(edge)
            else:
                current_flips.add(edge)
            accepted += 1
            if current_energy < best_energy:
                best, best_energy = current, current_energy
                best_flips = set(current_flips)
        temperature *= cooling
        if step % max(1, steps // 100) == 0:
            trace.append({"step": step, "energy": current_energy,
                          "best_energy": best_energy, "temperature": temperature})

    verification = verify_graph(best)
    return {
        "schema": "rre.sat-feedback-guided-annealing",
        "schema_version": 1,
        "steps_requested": steps,
        "steps_recorded": len(trace),
        "random_seed": random_seed,
        "initial_temperature": initial_temperature,
        "cooling": cooling,
        "sat_feedback_edge_count": len(feedback),
        "feedback_semantics": "measured edge weights only; not an UNSAT core",
        "accepted_moves": accepted,
        "best_energy": best_energy,
        "best_graph_sha256": best.digest(),
        "best_red_edges": best.edges(),
        "best_flipped_edges": [list(edge) for edge in sorted(best_flips)],
        "verification": verification,
        "trace": trace,
    }
