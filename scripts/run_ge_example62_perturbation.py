"""Search for a K43 witness within at most k edge flips of Ge et al. Example 6.2."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from pysat.card import CardEnc, EncType
from pysat.formula import CNF
from pysat.solvers import Glucose4

from rre.edge_perturbation import (
    apply_edge_flips,
    build_edge_flip_cnf,
    edge_flip_candidate_pool,
    monochromatic_k5s,
    near_monochromatic_k5e_buffer_edges,
)
from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.verify import verify_graph
from scripts.audit_ge_2022_example_6_2_matrix import (
    EXAMPLE_62_EXTRA_BLUE,
    make_matrices,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def proof_payload(proof: list[str] | None) -> tuple[str, str]:
    """Return a DRUP payload; an empty-clause fallback is checker-gated."""
    if proof:
        return "\n".join(proof) + "\n", "glucose4_exported_drup"
    return "0\n", "empty_clause_rup_fallback"


def conflict_feedback_payload(
    proof: list[str], pool: list[tuple[int, int]], cnf_sha256: str,
    solver_stats: dict[str, Any],
) -> dict[str, Any]:
    """Count edge-variable appearances in Glucose4 learned DRUP clauses.

    This is a solver-measured learned-clause participation score, not a
    variable activity dump, unsat core, or proof of edge necessity.
    """
    from collections import Counter

    counts: Counter[int] = Counter()
    learned_clauses = 0
    clauses_with_edge_variables = 0
    for raw in proof:
        line = raw.strip()
        if not line or line.startswith(("c", "s", "d")):
            continue
        try:
            literals = [int(token) for token in line.split()]
        except ValueError:
            continue
        if not literals or literals[-1] != 0:
            continue
        learned_clauses += 1
        clause_vars = [abs(lit) for lit in literals[:-1] if 0 < abs(lit) <= len(pool)]
        if clause_vars:
            clauses_with_edge_variables += 1
            counts.update(clause_vars)
    edge_weights = [
        {"edge": list(edge), "variable": index, "weight": counts[index]}
        for index, edge in enumerate(pool, 1)
    ]
    payload = {
        "schema": "rre.sat-learned-clause-edge-feedback",
        "schema_version": 1,
        "solver": "Glucose4",
        "measurement": "literal occurrence frequency in exported DRUP learned clauses",
        "source_cnf_sha256": cnf_sha256,
        "solver_conflicts": solver_stats.get("conflicts"),
        "solver_decisions": solver_stats.get("decisions"),
        "solver_propagations": solver_stats.get("propagations"),
        "learned_clause_count": learned_clauses,
        "learned_clauses_with_edge_variables": clauses_with_edge_variables,
        "edge_variable_count": len(pool),
        "edge_weights": edge_weights,
        "semantics": (
            "Heuristic solver feedback only. This is not an UNSAT core and not a per-variable "
            "internal activity score; it is literal occurrence frequency in added DRUP clauses."
        ),
    }
    payload["edge_weights_sha256"] = hashlib.sha256(
        json.dumps(edge_weights, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return payload


def ge_example_62_seed() -> Graph:
    """Reconstruct the exact Example 6.2 colouring audited by two RRE enumerators."""
    red_matrix, _ = make_matrices(EXAMPLE_62_EXTRA_BLUE)
    red_edges = [
        (u, v)
        for u in range(43)
        for v in range(u + 1, 43)
        if red_matrix[u][v]
    ]
    return Graph.from_edges(43, red_edges)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-flips", type=int, default=16)
    parser.add_argument("--include-buffer-edges", action="store_true")
    parser.add_argument("--conflict-budget", type=int, default=10_000_000)
    parser.add_argument("--drat-trim", type=Path)
    parser.add_argument("--proof-timeout-seconds", type=int, default=900)
    args = parser.parse_args()
    if args.max_flips < 1 or args.conflict_budget < 1 or args.proof_timeout_seconds < 1:
        parser.error("flip count and budgets must be positive")
    if args.drat_trim is not None and not args.drat_trim.is_file():
        parser.error("--drat-trim must point to an executable checker file")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    seed = ge_example_62_seed()
    violations = monochromatic_k5s(seed)
    pool = edge_flip_candidate_pool(seed)
    buffer_metadata = None
    if args.include_buffer_edges:
        buffer_edges, buffer_metadata = near_monochromatic_k5e_buffer_edges(seed, violations)
        pool = edge_flip_candidate_pool(seed, buffer_edges)
    clauses, metadata, pool = build_edge_flip_cnf(seed, pool)
    if not metadata["candidate_pool_covers_seed_violations"]:
        raise RuntimeError("candidate pool failed to cover a seed monochromatic K5")
    if metadata["empty_clause_count"]:
        raise RuntimeError("candidate pool leaves a fixed monochromatic K5")

    cnf = CNF(from_clauses=clauses)
    if args.max_flips < len(pool):
        cardinality = CardEnc.atmost(
            lits=list(range(1, len(pool) + 1)),
            bound=args.max_flips,
            encoding=EncType.seqcounter,
            top_id=len(pool),
        )
        for clause in cardinality.clauses:
            cnf.append(clause)

    cnf_path = args.output_dir / "ge-example62-at-most-k-flips.cnf"
    cnf.to_file(str(cnf_path))
    pool_path = args.output_dir / "candidate-edge-pool.json"
    write_json(pool_path, {
        "candidate_edges": [list(edge) for edge in pool],
        "variable_ids": {f"{u},{v}": index for index, (u, v) in enumerate(pool, 1)},
    })
    seed_path = args.output_dir / "seed-example62.json"
    write_json(seed_path, {
        "vertices": seed.n,
        "red_edges": seed.edges(),
        "graph_sha256": seed.digest(),
        "monochromatic_k5s": [
            {"color": color, "vertices": list(vertices)}
            for color, vertices in violations
        ],
    })

    started = time.monotonic()
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.set_phases([-variable for variable in range(1, len(pool) + 1)])
        solver.conf_budget(args.conflict_budget)
        result = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if result is True else None
        proof = solver.get_proof() if result is False else None
        solver_stats = solver.accum_stats()
    elapsed = time.monotonic() - started

    summary: dict[str, Any] = {
        **metadata,
        "buffer_pool": buffer_metadata,
        "solver": "Glucose4",
        "solver_status": "SAT" if result is True else "UNSAT" if result is False else "UNKNOWN",
        "status": "inconclusive",
        "max_flips": args.max_flips,
        "conflict_budget": args.conflict_budget,
        "solver_elapsed_seconds": elapsed,
        "solver_stats": solver_stats,
        "solver_conflicts": solver_stats.get("conflicts"),
        "solver_decisions": solver_stats.get("decisions"),
        "solver_propagations": solver_stats.get("propagations"),
        "cnf_path": cnf_path.name,
        "cnf_sha256": sha256_file(cnf_path),
        "candidate_pool_path": pool_path.name,
        "candidate_pool_sha256": sha256_file(pool_path),
        "seed_path": seed_path.name,
        "seed_file_sha256": sha256_file(seed_path),
        "interpretation": (
            "A verified SAT graph is a K43 witness. Verified UNSAT excludes only "
            "colourings obtained by at most max_flips changes within this exact "
            "candidate-edge pool around the Ge Example 6.2 seed. UNKNOWN is inconclusive."
        ),
    }

    if proof:
        feedback = conflict_feedback_payload(
            proof, pool, summary["cnf_sha256"], solver_stats
        )
        feedback_path = args.output_dir / "sat-conflict-feedback.json"
        write_json(feedback_path, feedback)
        summary["sat_feedback_path"] = feedback_path.name
        summary["sat_feedback_sha256"] = sha256_file(feedback_path)
        summary["sat_feedback_edge_weights_sha256"] = feedback["edge_weights_sha256"]

    if model is not None:
        values = {abs(literal): literal > 0 for literal in model}
        flipped = [
            edge for index, edge in enumerate(pool, 1)
            if values.get(index, False)
        ]
        candidate = apply_edge_flips(seed, flipped)
        verification = verify_graph(candidate)
        if not verification["valid"]:
            raise RuntimeError("SAT model failed independent K43 graph verification")
        witness_path = args.output_dir / "witness-k43.json"
        write_json(witness_path, {
            "vertices": candidate.n,
            "red_edges": candidate.edges(),
            "graph_sha256": candidate.digest(),
            "flipped_edges": [list(edge) for edge in flipped],
            "verification": verification,
        })
        summary.update({
            "status": "witness_found",
            "flipped_edge_count": len(flipped),
            "flipped_edges": [list(edge) for edge in flipped],
            "witness_path": witness_path.name,
            "witness_file_sha256": sha256_file(witness_path),
            "graph_sha256": candidate.digest(),
            "verification": verification,
        })
    elif result is False:
        proof_path = args.output_dir / "ge-example62-at-most-k-flips.drup"
        if args.drat_trim is not None or proof:
            proof_text, proof_source = proof_payload(proof)
            proof_path.write_text(proof_text, encoding="utf-8")
            summary["proof_path"] = proof_path.name
            summary["proof_sha256"] = sha256_file(proof_path)
            summary["proof_source"] = proof_source
            summary["proof_line_count"] = len(proof) if proof else 1
            if args.drat_trim is not None:
                check = verify_with_drat_trim(
                    cnf_path, proof_path, args.drat_trim,
                    timeout_seconds=args.proof_timeout_seconds,
                )
                summary["proof_check"] = check
                summary["status"] = (
                    "restricted_perturbation_unsat_verified"
                    if check.get("verified") else "unsat_unverified"
                )
            else:
                summary["status"] = "unsat_unverified"
        else:
            summary["status"] = "unsat_without_exported_proof"
    else:
        summary["status"] = "unknown"

    write_json(args.output_dir / "summary.json", summary)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
