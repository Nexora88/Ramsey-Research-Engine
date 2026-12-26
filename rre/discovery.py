"""Seeded, bounded 42-vertex mutation search with exact acceptance checks."""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from itertools import combinations
from pathlib import Path

from .catalog_audit import complement_graph
from .graph import Graph
from .isomorphism import canonical_record, verify_isomorphism_mapping, verify_mapping_between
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


def induced_seed_edges(source_graph: Graph, selected_vertices: list[int]) -> list[tuple[int, int]]:
    """Relabel an induced subgraph as a deterministic lower-order valid seed."""
    if len(selected_vertices) != 30 or len(set(selected_vertices)) != 30:
        raise ValueError("selected_vertices must contain 30 distinct vertices")
    if any(vertex < 0 or vertex >= source_graph.n for vertex in selected_vertices):
        raise ValueError("selected vertex is outside the source graph")
    relabel = {old: new for new, old in enumerate(selected_vertices)}
    return [
        (relabel[u], relabel[v])
        for u, v in source_graph.edges()
        if u in relabel and v in relabel
    ]


def _count_monochromatic_k5_python(
    vertices: int, red_edges: list[tuple[int, int]] | tuple[tuple[int, int], ...],
) -> int:
    """Independent pure-Python count of all red and blue K5 subgraphs."""
    red = {tuple(sorted(edge)) for edge in red_edges}
    count = 0
    for clique in combinations(range(vertices), 5):
        pairs = [(u, v) for u, v in combinations(clique, 2)]
        if all(edge in red for edge in pairs) or all(edge not in red for edge in pairs):
            count += 1
    return count


def _induced_subgraph_edges(
    source_graph: Graph, vertices: list[int],
) -> list[tuple[int, int]]:
    """Relabel an induced subgraph on a unique, ordered vertex subset."""
    if len(set(vertices)) != len(vertices):
        raise ValueError("induced-subgraph vertices must be unique")
    if any(type(vertex) is not int or vertex < 0 or vertex >= source_graph.n for vertex in vertices):
        raise ValueError("induced-subgraph vertex is outside the source graph")
    remap = {old: new for new, old in enumerate(vertices)}
    return [
        (min(remap[u], remap[v]), max(remap[u], remap[v]))
        for u, v in source_graph.edges()
        if u in remap and v in remap
    ]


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
    if trials < 0 or flips_per_trial < 1 or flips_per_trial > 861:
        raise ValueError("trials must be non-negative and flips_per_trial must be in [1, 861]")
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty set of 42-vertex graphs")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    known: dict[str, tuple[str, Graph]] = {}
    for graph in source_graphs:
        if not verify_graph(graph)["valid"]:
            raise ValueError("source catalog contains a graph with a monochromatic K5")
        canonical = canonical_record(graph, allow_colour_swap=allow_colour_swap)
        known[canonical.certificate_hex] = (graph.digest(), graph)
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
        duplicate_of: str | None = None
        duplicate_mapping: list[int] | None = None
        duplicate_colour_swapped: bool | None = None
        accepted = False
        reason = "monochromatic-K5"
        if check["valid"]:
            canonical = canonical_record(
                candidate, allow_colour_swap=allow_colour_swap
            )
            canonical_hash = canonical.certificate_sha256
            if canonical.certificate_hex not in known:
                known[canonical.certificate_hex] = (candidate.digest(), candidate)
                accepted = True
                reason = "new-canonical-class"
                from .catalog_audit import encode_graph6
                accepted_graph6.append(encode_graph6(candidate).decode("ascii"))
            else:
                duplicate_of, known_graph = known[canonical.certificate_hex]
                mapping = verify_mapping_between(
                    candidate, known_graph, allow_colour_swap=allow_colour_swap
                )
                if mapping is None:
                    raise RuntimeError("equal nauty certificates but no verified isomorphism map")
                duplicate_colour_swapped = not verify_isomorphism_mapping(
                    candidate, known_graph, mapping
                )
                if duplicate_colour_swapped and not verify_isomorphism_mapping(
                    candidate, complement_graph(known_graph), mapping
                ):
                    raise RuntimeError("duplicate map failed both colour orientations")
                duplicate_mapping = list(mapping)
                reason = "isomorphic-to-known"
        trial_record = DiscoveryTrial(
            trial=trial, source_sha256=source.digest(), seed=seed,
            flipped_edges=flips, candidate_sha256=candidate.digest(),
            exact_valid=bool(check["valid"]), accepted=accepted,
            canonical_sha256=canonical_hash, reason=reason,
        )
        record = asdict(trial_record)
        record["duplicate_of_sha256"] = duplicate_of
        record["duplicate_vertex_mapping"] = duplicate_mapping
        record["duplicate_colour_swapped"] = duplicate_colour_swapped
        trial_records.append(record)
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


def run_incremental_annealing_search(
    source_graphs: tuple[Graph, ...],
    output_dir: str | Path,
    *,
    attempts: int = 2,
    iterations_per_stage: int = 150_000,
    seed: int = 20261206,
    max_retries_per_stage: int = 2,
    time_budget_seconds: int = 4_800,
    allow_colour_swap: bool = True,
    resume: bool = False,
) -> dict[str, object]:
    """Build K30..K42 witnesses incrementally using native simulated annealing.

    Every stage must reach zero monochromatic K5s and pass the independent
    Python verifier before the next vertex is appended. This is a bounded,
    reproducible search strategy inspired by the incremental construction
    described by McKay-Radziszowski; it is not an exhaustive classification.
    """
    import time

    from .catalog_audit import encode_graph6
    from .native import (
        count_monochromatic_k5_native,
        native_available,
        simulated_annealing_k5_native,
    )

    if not native_available():
        raise RuntimeError("the compiled RRE native extension is required")
    if attempts < 1 or iterations_per_stage < 1 or max_retries_per_stage < 0:
        raise ValueError("attempts/iterations must be positive and retries non-negative")
    if time_budget_seconds < 1:
        raise ValueError("time_budget_seconds must be positive")
    if type(allow_colour_swap) is not bool or type(resume) is not bool:
        raise TypeError("allow_colour_swap and resume must be bool values")
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty set of 42-vertex graphs")

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    checkpoint_path = root / "incremental.checkpoint.json"
    config = {
        "schema": "rre.mckay42-incremental-annealing/v2",
        "seed": seed,
        "attempts": attempts,
        "iterations_per_stage": iterations_per_stage,
        "max_retries_per_stage": max_retries_per_stage,
        "time_budget_seconds": time_budget_seconds,
        "allow_colour_swap": allow_colour_swap,
    }
    if resume:
        payload = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if payload.get("config") != config:
            raise ValueError("incremental checkpoint configuration mismatch")
        active = payload.get("active_attempt")
        completed = payload.get("completed_attempts", [])
        stage_log = payload.get("stage_log", [])
        accepted_records = payload.get("accepted_records", [])
    else:
        if checkpoint_path.exists():
            raise FileExistsError("checkpoint exists; use resume=True or a new output directory")
        active = None
        completed = []
        stage_log = []
        accepted_records = []

    known: dict[str, tuple[str, Graph]] = {}
    for graph in source_graphs:
        if not verify_graph(graph)["valid"]:
            raise ValueError("source catalog contains an invalid K5-avoiding witness")
        canonical = canonical_record(graph, allow_colour_swap=allow_colour_swap)
        known[canonical.certificate_hex] = (graph.digest(), graph)

    accepted_graphs: list[Graph] = []
    for record in accepted_records:
        graph = Graph.from_edges(42, record["red_edges"])
        if not verify_graph(graph)["valid"]:
            raise ValueError("checkpoint contains an invalid accepted graph")
        if record["classification"]["status"] == "new-isomorphism-class":
            canonical = canonical_record(graph, allow_colour_swap=allow_colour_swap)
            known[canonical.certificate_hex] = (graph.digest(), graph)
            accepted_graphs.append(graph)

    def save_checkpoint() -> None:
        body = {
            "config": config,
            "active_attempt": active,
            "completed_attempts": completed,
            "stage_log": stage_log,
            "accepted_records": accepted_records,
        }
        temporary = checkpoint_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        temporary.replace(checkpoint_path)

    started = time.monotonic()
    while len(completed) < attempts:
        if time.monotonic() - started >= time_budget_seconds:
            break
        if active is None:
            attempt_number = len(completed) + 1
            active = {
                "attempt": attempt_number,
                "order": 30,
                "base_edges": [],
                "candidate_edges": None,
                "retries": 0,
                "stage_records": [],
            }

        order = int(active["order"])
        base_edges = [tuple(edge) for edge in active["base_edges"]]
        retry = int(active["retries"])
        stage_seed = seed + int(active["attempt"]) * 1_000_003 + order * 1_009 + retry
        rng = random.Random(stage_seed)
        seed_source_index: int | None = None
        seed_vertices: list[int] | None = None
        seed_source_sha256: str | None = None
        if order == 30:
            # Start from a guaranteed K5-free induced subgraph of a verified
            # catalogue core, never from an unconstrained random 2-colouring.
            # Each retry gets a reproducible, independently sampled core subset.
            source_order = list(range(len(source_graphs)))
            random.Random(seed ^ 0x5A17C0DE).shuffle(source_order)
            source_slot = (
                (int(active["attempt"]) - 1) * (max_retries_per_stage + 1) + retry
            )
            seed_source_index = source_order[source_slot % len(source_order)]
            seed_source = source_graphs[seed_source_index]
            seed_vertices = sorted(rng.sample(range(seed_source.n), order))
            seed_source_sha256 = seed_source.digest()
            initial_edges = _induced_subgraph_edges(seed_source, seed_vertices)
        else:
            if len(base_edges) == 0 and order > 1:
                raise RuntimeError("checkpoint lost the verified previous-order core")
            initial_edges = base_edges + [
                (vertex, order - 1) for vertex in range(order - 1)
                if rng.getrandbits(1)
            ]

        # Cross-check the annealer's energy with the separate exact K5 counter.
        # A disagreement is an implementation defect, not a search failure.
        reference_initial_energy = _count_monochromatic_k5_python(order, initial_edges)
        native_initial_energy = count_monochromatic_k5_native(order, initial_edges)
        if native_initial_energy != reference_initial_energy:
            raise RuntimeError("native exact counter disagrees with pure-Python K5 count")
        stage_started = time.monotonic()
        result = simulated_annealing_k5_native(
            order, initial_edges,
            iterations=iterations_per_stage,
            seed=stage_seed,
            initial_temperature=4.0,
            cooling_rate=0.999995,
        )
        elapsed = time.monotonic() - stage_started
        best_edges = [tuple(edge) for edge in result["best_red_edges"]]
        reference_best_energy = _count_monochromatic_k5_python(order, best_edges)
        native_best_energy = count_monochromatic_k5_native(order, best_edges)
        if native_best_energy != reference_best_energy:
            raise RuntimeError("native exact counter disagrees with pure-Python K5 count")
        if int(result["initial_energy"]) != reference_initial_energy:
            raise RuntimeError(
                "annealing initial_energy disagrees with independent pure-Python K5 count"
            )
        if int(result["best_energy"]) != reference_best_energy:
            raise RuntimeError(
                "annealing best_energy disagrees with independent pure-Python K5 count"
            )
        candidate = Graph.from_edges(order, best_edges)
        exact = verify_graph(candidate)
        stage = {
            "attempt": active["attempt"],
            "order": order,
            "retry": retry,
            "seed": stage_seed,
            "seed_source_index": seed_source_index,
            "seed_source_sha256": seed_source_sha256,
            "seed_vertices": seed_vertices,
            "iterations_requested": iterations_per_stage,
            "iterations_run": result["iterations_run"],
            "initial_energy": result["initial_energy"],
            "initial_energy_exact_counter": reference_initial_energy,
            "initial_energy_native_counter": native_initial_energy,
            "best_energy": result["best_energy"],
            "best_energy_exact_counter": reference_best_energy,
            "best_energy_native_counter": native_best_energy,
            "elapsed_seconds": elapsed,
            "candidate_sha256": candidate.digest(),
            "exact_verifier_valid": bool(exact["valid"]),
            "native_witness_verified": result.get("witness_verified"),
        }
        stage_log.append(stage)
        active["stage_records"].append(stage)
        if int(result["best_energy"]) == 0 and exact["valid"]:
            if order == 42:
                canonical = canonical_record(candidate, allow_colour_swap=allow_colour_swap)
                duplicate = known.get(canonical.certificate_hex)
                duplicate_record: dict[str, object] | None = None
                if duplicate is None:
                    known[canonical.certificate_hex] = (candidate.digest(), candidate)
                    accepted_graphs.append(candidate)
                    duplicate_record = {"status": "new-isomorphism-class"}
                else:
                    duplicate_digest, duplicate_graph = duplicate
                    mapping = verify_mapping_between(
                        candidate, duplicate_graph, allow_colour_swap=allow_colour_swap
                    )
                    if mapping is None:
                        raise RuntimeError("equal canonical certificates lacked a verified mapping")
                    colour_swapped = not verify_isomorphism_mapping(
                        candidate, duplicate_graph, mapping
                    )
                    if colour_swapped and not verify_isomorphism_mapping(
                        candidate, complement_graph(duplicate_graph), mapping
                    ):
                        raise RuntimeError("duplicate mapping failed colour-orientation audit")
                    duplicate_record = {
                        "status": "known-isomorphism-class",
                        "duplicate_of_sha256": duplicate_digest,
                        "vertex_mapping": list(mapping),
                        "colour_swapped": colour_swapped,
                    }
                accepted_records.append({
                    "attempt": active["attempt"],
                    "graph_sha256": candidate.digest(),
                    "canonical_sha256": canonical.certificate_sha256,
                    "verification": exact,
                    "classification": duplicate_record,
                    "red_edges": candidate.edges(),
                })
                completed.append({
                    "attempt": active["attempt"],
                    "status": "reached_order_42",
                    "stage_count": len(active["stage_records"]),
                })
                active = None
            else:
                active["base_edges"] = [list(edge) for edge in best_edges]
                active["order"] = order + 1
                active["retries"] = 0
        elif retry < max_retries_per_stage:
            active["retries"] = retry + 1
        else:
            completed.append({
                "attempt": active["attempt"],
                "status": "stalled",
                "stalled_order": order,
                "stage_count": len(active["stage_records"]),
            })
            active = None
        save_checkpoint()

    save_checkpoint()
    if accepted_graphs:
        (root / "accepted_42.graph6").write_text(
            "\n".join(encode_graph6(graph).decode("ascii") for graph in accepted_graphs)
            + "\n",
            encoding="ascii",
        )
    (root / "accepted_42.json").write_text(
        json.dumps(accepted_records, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (root / "stages.jsonl").write_text(
        "".join(json.dumps(item, sort_keys=True) + "\n" for item in stage_log),
        encoding="utf-8",
    )
    summary = {
        **config,
        "status": "attempts-completed" if len(completed) == attempts else "time-budget-exhausted",
        "completed_attempts": completed,
        "new_isomorphism_classes": len(accepted_graphs),
        "accepted_records": "accepted_42.json",
        "stage_log": "stages.jsonl",
        "checkpoint": checkpoint_path.name,
        "interpretation": (
            "Only zero-energy stages independently verified by RRE are extended. "
            "A new candidate is new only after exact nauty canonical comparison. "
            "Stalled attempts and time-budget exhaustion are inconclusive; they "
            "do not establish catalogue completeness."
        ),
    }
    (root / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary
