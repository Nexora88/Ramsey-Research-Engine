"""Deterministic SAT-feedback-aware simulated-annealing candidate generator.

The feedback input must be explicit edge weights exported by an instrumented SAT
run (for example, variables recurring in conflicts). It is deliberately not
called an UNSAT core: Glucose4 conflict statistics do not imply an assumption
core. Every candidate is checked by the independent RRE graph verifier.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from itertools import combinations
from collections.abc import Iterable

from rre.edge_perturbation import apply_edge_flips, monochromatic_k5s
from rre.graph import Graph
from rre.verify import verify_graph


class _IncrementalK5State:
    """Maintain exact monochromatic-K5 count/support under single-edge flips."""

    def __init__(self, graph: Graph):
        self.graph = graph
        self.violations = {tuple(vertices): color for color, vertices in monochromatic_k5s(graph)}
        self.support: Counter[tuple[int, int]] = Counter()
        for vertices in self.violations:
            for edge in combinations(vertices, 2):
                self.support[edge] += 1

    def propose(self, edge: tuple[int, int]):
        u, v = edge
        edge_is_red = bool(self.graph.adjacency[u] & (1 << v))
        remaining = [x for x in range(self.graph.n) if x != u and x != v]
        changes = []
        for triple in combinations(remaining, 3):
            group = tuple(sorted((u, v, *triple)))
            red_count = sum(
                bool(self.graph.adjacency[a] & (1 << b))
                for a, b in combinations(group, 2) if (a, b) != edge
            )
            if red_count == 9:
                new_color = None if edge_is_red else "red"
            elif red_count == 0:
                new_color = "blue" if edge_is_red else None
            else:
                new_color = None
            old_color = self.violations.get(group)
            if old_color != new_color:
                changes.append((group, old_color, new_color))
        return changes

    def commit(self, edge: tuple[int, int], changes) -> int:
        for group, old_color, new_color in changes:
            if old_color is not None:
                del self.violations[group]
                for pair in combinations(group, 2):
                    self.support[pair] -= 1
                    if self.support[pair] == 0:
                        del self.support[pair]
            if new_color is not None:
                self.violations[group] = new_color
                for pair in combinations(group, 2):
                    self.support[pair] += 1
        self.graph = apply_edge_flips(self.graph, [edge])
        return len(self.violations)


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
        if not math.isfinite(float(weight)) or weight < 0:
            raise ValueError("SAT feedback weights must be finite and nonnegative")
        feedback[(u, v)] += float(weight)

    state = _IncrementalK5State(seed_graph)
    current = seed_graph
    current_flips: set[tuple[int, int]] = set()
    best = current
    best_flips: set[tuple[int, int]] = set()
    best_energy = len(state.violations)
    current_energy = best_energy
    temperature = initial_temperature
    accepted = 0
    trace: list[dict[str, float | int]] = []

    for step in range(steps):
        support = Counter(state.support)
        for edge, weight in feedback.items():
            support[edge] += weight
        if not support or current_energy == 0:
            break
        edges = list(support)
        weights = [float(support[edge]) for edge in edges]
        edge = rng.choices(edges, weights=weights, k=1)[0]
        changes = state.propose(edge)
        candidate_energy = current_energy + sum(
            int(new_color is not None) - int(old_color is not None)
            for _, old_color, new_color in changes
        )
        delta = candidate_energy - current_energy
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current_energy = state.commit(edge, changes)
            current = state.graph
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
