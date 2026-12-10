"""Orchestrated canonical SAT frontier expansion with persistent experiment records."""
from __future__ import annotations

import hashlib
import subprocess
from collections.abc import Sequence
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from .canonical import canonicalize_edge_set, canonicalize_graphs
from .core_generators import generate_circulant_cores
from .experiment_ledger import ExperimentLedger, experiment_id
from .graph import Graph
from .graph6 import decode_graph6_extended, encode_graph6_extended
from .sat_expansion import build_extension_cnf, enumerate_extension_models, verify_drat_proof
from .verify import find_monochromatic_k5


def _solver_version() -> str:
    try:
        return version("python-sat")
    except PackageNotFoundError:
        return "unavailable"


def run_one_layer(
    core: Graph,
    *,
    ledger_path: str | Path,
    solver_name: str = "glucose4",
    conflict_budget: int | None = None,
    max_unique_models: int | None = 100,
    drat_trim: str | None = "drat-trim",
    labelg: str = "labelg",
) -> dict[str, Any]:
    """Run, deduplicate, and record every distinct extension of one canonical core."""
    movable = [(vertex, core.n) for vertex in range(core.n)]
    canonical = canonicalize_edge_set(
        core, movable, movable_vertices=range(core.n),
        executable=labelg, colour_policy="swap", allow_appended_vertex=True,
    )
    canonical_core = canonical.canonical_graph
    formula = build_extension_cnf(canonical_core)
    budget = {
        "conflicts_per_solve": conflict_budget,
        "max_unique_models": max_unique_models,
    }
    identity = experiment_id(
        canonical_graph_sha256=canonical.record.canonical_sha256,
        canonical_order=core.n + 1,
        formula_sha256=formula.sha256,
        canonical_movable_edges=[list(edge) for edge in canonical.canonical_movable_edges],
        solver=solver_name,
        solver_version=_solver_version(),
        budget=budget,
        task_kind="enumerate_all_models",
        canonicalization_policy="nauty_traces_colour_swap",
        source_graph_sha256=core.digest(),
    )
    ledger = ExperimentLedger(ledger_path)
    completed = ledger.completed_record(identity)
    if completed is not None:
        restored = [
            decode_graph6_extended(value.encode("ascii"))
            for value in completed.get("models_graph6", [])
        ]
        return {
            "status": "SKIPPED_EXACT_COMPLETED",
            "experiment_id": identity,
            "models": restored,
            "unique_models": len(restored),
        }

    solver_key = hashlib.sha256(f"{solver_name}:{_solver_version()}".encode("utf-8")).hexdigest()[:12]
    checkpoint = (
        Path(ledger_path).parent
        / "checkpoints"
        / f"{canonical.record.canonical_sha256}_{formula.sha256}_{solver_key}.json"
    )
    result = enumerate_extension_models(
        canonical_core,
        solver_name=solver_name,
        conflict_budget=conflict_budget,
        max_unique_models=max_unique_models,
        canonicalize=True,
        labelg=labelg,
        produce_proof=True,
        checkpoint_path=checkpoint,
    )
    proof_audit: dict[str, Any] | None = None
    proof_file: str | None = None
    dimacs_file: str | None = None
    status = result["status"]
    if status == "ENUMERATION_EXHAUSTIVE_UNVERIFIED" and result.get("proof"):
        proof_dir = Path(ledger_path).parent / "proofs"
        proof_dir.mkdir(parents=True, exist_ok=True)
        dimacs_hash = hashlib.sha256(result["dimacs"]).hexdigest()
        proof_hash = hashlib.sha256(result["proof"]).hexdigest()
        dimacs_path = proof_dir / f"{dimacs_hash}.cnf"
        proof_path = proof_dir / f"{proof_hash}.drat"
        if not dimacs_path.exists():
            dimacs_path.write_bytes(result["dimacs"])
        if not proof_path.exists():
            proof_path.write_bytes(result["proof"])
        if hashlib.sha256(dimacs_path.read_bytes()).hexdigest() != dimacs_hash:
            raise RuntimeError("archived enumeration DIMACS hash mismatch")
        if hashlib.sha256(proof_path.read_bytes()).hexdigest() != proof_hash:
            raise RuntimeError("archived DRAT proof hash mismatch")
        dimacs_file, proof_file = str(dimacs_path), str(proof_path)
        if drat_trim:
            try:
                proof_audit = verify_drat_proof(
                    result["dimacs"], result["proof"], checker=drat_trim
                )
            except (RuntimeError, subprocess.TimeoutExpired) as exc:
                proof_audit = {"verified": False, "error": str(exc)}
            if proof_audit.get("verified"):
                status = "MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED"

    ledger.append({
        "experiment_id": identity,
        "task_kind": "enumerate_all_models",
        "status": status,
        "source_graph_sha256": core.digest(),
        "canonical_graph_sha256": canonical.record.canonical_sha256,
        "canonical_order": core.n + 1,
        "source_order": core.n,
        "canonical_movable_edges": [list(edge) for edge in canonical.canonical_movable_edges],
        "formula_sha256": formula.sha256,
        "enumeration_dimacs_sha256": result.get("enumeration_dimacs_sha256"),
        "solver": solver_name,
        "solver_version": _solver_version(),
        "budget": budget,
        "raw_models": result.get("raw_models", 0),
        "unique_models": result.get("unique_models", 0),
        "blocking_clauses": result.get("blocking_clauses", 0),
        "proof_audit": proof_audit,
        "proof_file": proof_file,
        "checkpoint_file": str(checkpoint),
        "dimacs_file": dimacs_file,
        "models_graph6": [encode_graph6_extended(graph).decode("ascii") for graph in result.get("models", [])],
    })
    return {**result, "status": status, "experiment_id": identity, "proof_audit": proof_audit}


def run_circulant_frontier(
    *,
    start_order: int = 20,
    target_order: int = 24,
    ledger_path: str | Path,
    max_seed_cores: int = 100,
    max_unique_models_per_core: int = 100,
    max_frontier: int = 1000,
    conflict_budget: int | None = None,
    drat_trim: str | None = "drat-trim",
    labelg: str = "labelg",
    seed_graphs: Sequence[Graph] | None = None,
    seed_catalogue_sha256: str | None = None,
) -> dict[str, Any]:
    """Generate or load structured seeds and expand with canonical dedup."""
    if not (5 <= start_order <= target_order):
        raise ValueError("require 5 <= start_order <= target_order")
    if max_seed_cores < 1 or max_unique_models_per_core < 1 or max_frontier < 1:
        raise ValueError("frontier limits must all be positive")
    if seed_graphs is None:
        seeds = list(generate_circulant_cores(
            start_order, max_cores=max_seed_cores,
            canonical_deduplicate=True, labelg=labelg,
        ))
    else:
        seeds = []
        seen_seeds: set[str] = set()
        for seed in seed_graphs:
            if seed.n != start_order:
                raise ValueError("loaded seed graph order does not match start_order")
            if find_monochromatic_k5(seed) is not None:
                raise ValueError("loaded seed catalogue contains a monochromatic K5")
            record = canonicalize_graphs(
                [seed], executable=labelg, colour_policy="swap"
            )[0]
            if record.canonical_sha256 in seen_seeds:
                continue
            seen_seeds.add(record.canonical_sha256)
            seeds.append(decode_graph6_extended(record.canonical_graph6.encode("ascii")))
        seeds = seeds[:max_seed_cores]
    frontier = seeds
    layer_reports: list[dict[str, Any]] = []
    while frontier and frontier[0].n < target_order:
        next_frontier: list[Graph] = []
        seen: set[str] = set()
        reports: list[dict[str, Any]] = []
        for core in frontier:
            report = run_one_layer(
                core, ledger_path=ledger_path, conflict_budget=conflict_budget,
                max_unique_models=max_unique_models_per_core,
                drat_trim=drat_trim, labelg=labelg,
            )
            reports.append({
                "source_graph_sha256": core.digest(),
                "status": report["status"],
                "unique_models": report.get("unique_models", 0),
                "experiment_id": report.get("experiment_id"),
            })
            for child in report.get("models", []):
                canonical_child = canonicalize_graphs(
                    [child], executable=labelg, colour_policy="swap"
                )[0]
                if canonical_child.canonical_sha256 in seen:
                    continue
                seen.add(canonical_child.canonical_sha256)
                next_frontier.append(child)
                if len(next_frontier) >= max_frontier:
                    break
            if len(next_frontier) >= max_frontier:
                break
        layer_reports.append({
            "source_order": frontier[0].n,
            "target_order": frontier[0].n + 1,
            "source_count": len(frontier),
            "next_frontier_count": len(next_frontier),
            "experiments": reports,
            "frontier_truncated": len(next_frontier) >= max_frontier,
            "all_source_enumerations_proof_verified": all(
                item["status"] in {"MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED", "SKIPPED_EXACT_COMPLETED"}
                for item in reports
            ),
        })
        frontier = next_frontier
    all_layers_proof_verified = bool(seeds) and bool(layer_reports) and all(
        layer["all_source_enumerations_proof_verified"] and not layer["frontier_truncated"]
        for layer in layer_reports
    )
    return {
        "status": (
            "no_valid_seeds" if not seeds
            else "proof_verified_for_selected_circulant_frontiers" if all_layers_proof_verified
            else "bounded_or_inconclusive"
        ),
        "start_order": start_order,
        "target_order": target_order,
        "seed_count": len(seeds),
        "seed_catalogue_sha256": seed_catalogue_sha256,
        "final_frontier_count": len(frontier),
        "layers": layer_reports,
        "all_layers_proof_verified": all_layers_proof_verified,
        "scope": "structured-circulant-seed-subfamily_only_not_a_complete_K_m_census",
    }
