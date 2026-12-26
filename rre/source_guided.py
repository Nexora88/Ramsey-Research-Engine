"""Source-guided K42 control, perturbation, and structural-move campaign.

The induced-prefix phase is a deterministic correctness control: K30..K42
are induced subgraphs of a verified source K42. Discovery trials then perturb
the source colouring, optionally apply alternating-cycle colour swaps, run
native annealing, and gate every retained K42 through exact verification and
nauty canonical comparison. A bounded zero-yield run is inconclusive.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
from pathlib import Path
from typing import Any

from .catalog_audit import encode_graph6
from .graph import Graph
from .isomorphism import canonical_record, verify_mapping_between
from .native import count_monochromatic_k5_native, native_available, simulated_annealing_k5_native
from .verify import verify_graph


def count_monochromatic_k5_python(graph: Graph) -> int:
    """Independent exact count of red and blue K5s using Python bitsets."""
    full = (1 << graph.n) - 1
    blue_rows = tuple((~row) & full & ~(1 << i) for i, row in enumerate(graph.adjacency))
    total = 0
    for vertices in itertools.combinations(range(graph.n), 5):
        mask = sum(1 << v for v in vertices)
        # In a five-vertex subset, a monochromatic clique has degree four
        # at every vertex in the induced subgraph.
        red = all((graph.adjacency[v] & mask).bit_count() == 4 for v in vertices)
        if red:
            total += 1
            continue
        blue = all((blue_rows[v] & mask).bit_count() == 4 for v in vertices)
        if blue:
            total += 1
    return total


def induced_prefix(source: Graph, ordered_vertices: list[int], order: int) -> Graph:
    """Return the induced graph on the first 'order' vertices, relabelled."""
    if not 0 <= order <= len(ordered_vertices):
        raise ValueError("order must be within the supplied vertex ordering")
    chosen = ordered_vertices[:order]
    if len(set(chosen)) != len(chosen) or any(v < 0 or v >= source.n for v in chosen):
        raise ValueError("vertex ordering must contain distinct valid source vertices")
    relabel = {old: new for new, old in enumerate(chosen)}
    edges = [
        (relabel[u], relabel[v])
        for u, v in source.edges()
        if u in relabel and v in relabel
    ]
    return Graph.from_edges(order, edges)


def alternating_cycles(
    graph: Graph, limit: int, rng: random.Random,
) -> list[tuple[int, int, int, int]]:
    """Sample distinct 4-cycles whose edge colours alternate red/blue."""
    if limit == 0:
        return []
    if limit < 0:
        raise ValueError("limit must be non-negative")
    found: list[tuple[int, int, int, int]] = []
    vertices = list(range(graph.n))
    rng.shuffle(vertices)
    for subset in itertools.combinations(vertices, 4):
        a = subset[0]
        for b, c, d in itertools.permutations(subset[1:]):
            colours = (
                bool(graph.adjacency[a] & (1 << b)),
                bool(graph.adjacency[b] & (1 << c)),
                bool(graph.adjacency[c] & (1 << d)),
                bool(graph.adjacency[d] & (1 << a)),
            )
            if colours[0] == colours[2] and colours[1] == colours[3] and colours[0] != colours[1]:
                found.append((a, b, c, d))
                break
        if len(found) >= limit:
            break
    return found

def swap_alternating_cycle(graph: Graph, cycle: tuple[int, int, int, int]) -> Graph:
    """Swap the two edge colours on one 4-cycle; caller must re-verify K5-freeness."""
    red = {tuple(edge) for edge in graph.edges()}
    a, b, c, d = cycle
    for u, v in ((a, b), (b, c), (c, d), (d, a)):
        edge = (min(u, v), max(u, v))
        if edge in red:
            red.remove(edge)
        else:
            red.add(edge)
    return Graph.from_edges(graph.n, sorted(red))


def _classify_against_known(
    candidate: Graph, known: dict[str, tuple[str, Graph]], allow_colour_swap: bool,
) -> dict[str, Any]:
    canonical = canonical_record(candidate, allow_colour_swap=allow_colour_swap)
    previous = known.get(canonical.certificate_hex)
    if previous is None:
        known[canonical.certificate_hex] = (candidate.digest(), candidate)
        return {"status": "new-isomorphism-class", "canonical_sha256": canonical.certificate_sha256}
    digest, graph = previous
    mapping = verify_mapping_between(candidate, graph, allow_colour_swap=allow_colour_swap)
    if mapping is None:
        raise RuntimeError("equal nauty certificates lacked a verified isomorphism mapping")
    return {
        "status": "known-isomorphism-class",
        "canonical_sha256": canonical.certificate_sha256,
        "duplicate_of_sha256": digest,
        "vertex_mapping": list(mapping),
    }


def run_source_guided_campaign(
    source_graphs: tuple[Graph, ...],
    output_dir: str | Path,
    *,
    trials: int = 8,
    seed: int = 20261225,
    perturbation_sizes: tuple[int, ...] = (1, 2, 4, 8),
    annealing_iterations: int = 100_000,
    cycles_per_trial: int = 16,
    allow_colour_swap: bool = True,
) -> dict[str, Any]:
    """Run a reproducible source-induced control and bounded source-guided search."""
    if not native_available():
        raise RuntimeError("the compiled RRE native extension is required")
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty collection of K42 graphs")
    if trials < 1 or annealing_iterations < 0 or cycles_per_trial < 0:
        raise ValueError("trials must be positive; iteration and cycle budgets non-negative")
    if not perturbation_sizes or any(k < 0 or k > 861 for k in perturbation_sizes):
        raise ValueError("perturbation sizes must be between 0 and 861")
    if any(not verify_graph(graph)["valid"] for graph in source_graphs):
        raise ValueError("all source K42 graphs must independently pass exact K5 verification")

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    known: dict[str, tuple[str, Graph]] = {}
    for source in source_graphs:
        record = canonical_record(source, allow_colour_swap=allow_colour_swap)
        known[record.certificate_hex] = (source.digest(), source)

    source = source_graphs[0]
    selected = sorted(rng.sample(range(42), 30))
    remaining = [v for v in range(42) if v not in set(selected)]
    rng.shuffle(remaining)
    vertex_order = selected + remaining
    control_records: list[dict[str, Any]] = []
    for order in range(30, 43):
        graph = induced_prefix(source, vertex_order, order)
        native_energy = count_monochromatic_k5_native(order, [tuple(e) for e in graph.edges()])
        python_energy = count_monochromatic_k5_python(graph)
        exact = verify_graph(graph)
        if native_energy != python_energy:
            raise RuntimeError(
                f"native/Python energy mismatch at K{order}: "
                f"{native_energy} != {python_energy}"
            )
        if native_energy != 0 or not exact["valid"]:
            raise RuntimeError(f"source-induced K{order} failed the K5-free control")
        control_records.append({
            "order": order, "source_sha256": source.digest(),
            "source_vertices": vertex_order[:order],
            "native_energy": native_energy, "python_energy": python_energy,
            "independent_verifier_valid": exact["valid"], "graph_sha256": graph.digest(),
        })

    edge_pool = [(u, v) for u in range(42) for v in range(u + 1, 42)]
    trials_log: list[dict[str, Any]] = []
    new_graphs: list[Graph] = []
    for trial in range(1, trials + 1):
        source_index = (trial - 1) % len(source_graphs)
        trial_source = source_graphs[source_index]
        perturbation_size = perturbation_sizes[(trial - 1) % len(perturbation_sizes)]
        start_edges = {tuple(edge) for edge in trial_source.edges()}
        flipped = rng.sample(edge_pool, perturbation_size)
        for edge in flipped:
            if edge in start_edges:
                start_edges.remove(edge)
            else:
                start_edges.add(edge)
        start = Graph.from_edges(42, sorted(start_edges))
        start_energy_native = count_monochromatic_k5_native(42, [tuple(e) for e in start.edges()])
        start_energy_python = count_monochromatic_k5_python(start)
        start_exact = verify_graph(start)
        if start_energy_native != start_energy_python:
            raise RuntimeError("native/Python energy mismatch for perturbed start")

        cycle_records: list[dict[str, Any]] = []
        cycle_candidates = alternating_cycles(start, cycles_per_trial, rng)
        anneal_starts: list[tuple[str, Graph]] = [("edge-perturbed-source", start)]
        for cycle_index, cycle in enumerate(cycle_candidates):
            changed = swap_alternating_cycle(start, cycle)
            energy_native = count_monochromatic_k5_native(42, [tuple(e) for e in changed.edges()])
            energy_python = count_monochromatic_k5_python(changed)
            if energy_native != energy_python:
                raise RuntimeError("native/Python energy mismatch after alternating-cycle move")
            exact = verify_graph(changed)
            cycle_records.append({
                "cycle": list(cycle), "energy": energy_native,
                "independent_verifier_valid": exact["valid"],
            })
            if exact["valid"] and energy_native == 0:
                anneal_starts.append((f"alternating-cycle-{cycle_index}", changed))

        starts_results: list[dict[str, Any]] = []
        for start_index, (start_kind, anneal_start) in enumerate(anneal_starts):
            result = simulated_annealing_k5_native(
                42, [tuple(e) for e in anneal_start.edges()],
                iterations=annealing_iterations,
                seed=seed + trial * 100_003 + start_index,
                initial_temperature=3.0,
                cooling_rate=0.99998,
            )
            candidate = Graph.from_edges(42, [tuple(e) for e in result["best_red_edges"]])
            native_best = count_monochromatic_k5_native(42, [tuple(e) for e in candidate.edges()])
            python_best = count_monochromatic_k5_python(candidate)
            if native_best != python_best or native_best != int(result["best_energy"]):
                raise RuntimeError("annealing energy failed independent Python recount")
            exact = verify_graph(candidate)
            classification = None
            if native_best == 0 and exact["valid"]:
                classification = _classify_against_known(candidate, known, allow_colour_swap)
                if classification["status"] == "new-isomorphism-class":
                    new_graphs.append(candidate)
            starts_results.append({
                "start_kind": start_kind,
                "seed": seed + trial * 100_003 + start_index,
                "initial_energy": result["initial_energy"],
                "best_energy": result["best_energy"],
                "iterations_run": result["iterations_run"],
                "native_recount": native_best,
                "python_recount": python_best,
                "independent_verifier_valid": exact["valid"],
                "candidate_sha256": candidate.digest(),
                "classification": classification,
            })
        trials_log.append({
            "trial": trial,
            "source_index": source_index,
            "source_sha256": trial_source.digest(),
            "perturbation_size": perturbation_size,
            "flipped_edges": [list(edge) for edge in flipped],
            "start_native_energy": start_energy_native,
            "start_python_energy": start_energy_python,
            "start_independent_verifier_valid": start_exact["valid"],
            "alternating_cycle_checks": cycle_records,
            "annealing_starts": starts_results,
        })

    candidate_path = root / "new_k42_candidates.graph6"
    candidate_path.write_text(
        "".join(encode_graph6(graph).decode("ascii") + "\n" for graph in new_graphs),
        encoding="ascii",
    )
    (root / "induced_control.json").write_text(
        json.dumps(control_records, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    trial_path = root / "source_guided_trials.json"
    trial_path.write_text(json.dumps(trials_log, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = {
        "schema": "rre.source-guided-k42-control/v1",
        "seed": seed, "source_catalog_size": len(source_graphs),
        "control_stages": len(control_records),
        "control_orders": [record["order"] for record in control_records],
        "trials": trials, "perturbation_sizes": list(perturbation_sizes),
        "source_start_schedule": [
            {
                "trial": index + 1,
                "source_index": index % len(source_graphs),
                "source_sha256": source_graphs[index % len(source_graphs)].digest(),
                "perturbation_size": perturbation_sizes[index % len(perturbation_sizes)],
            }
            for index in range(trials)
        ],
        "source_start_schedule": [
            {"trial": index + 1, "source_index": index % len(source_graphs),
             "source_sha256": source_graphs[index % len(source_graphs)].digest(),
             "perturbation_size": perturbation_sizes[index % len(perturbation_sizes)]}
            for index in range(trials)
        ],
        "annealing_iterations": annealing_iterations, "cycles_per_trial": cycles_per_trial,
        "new_k42_isomorphism_classes": len(new_graphs),
        "candidate_file": candidate_path.name, "control_file": "induced_control.json",
        "trial_log": trial_path.name,
        "sha256": {
            "candidate_file": hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
            "control_file": hashlib.sha256(
                (root / "induced_control.json").read_bytes()
            ).hexdigest(),
            "trial_log": hashlib.sha256(trial_path.read_bytes()).hexdigest(),
        },
        "scope": (
            "The K30..K42 sequence is an induced-subgraph correctness control. "
            "The bounded source-guided search is not exhaustive; zero new classes "
            "does not imply catalogue completeness or global K43 impossibility."
        ),
    }
    (root / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + chr(10), encoding="utf-8"
    )
    return summary
