"""Run an exact, certificate-aware SAT search in the K(22,22) two-block family."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from pysat.formula import CNF
from pysat.solvers import Glucose4

from rre.external_proof import verify_with_drat_trim
from rre.two_block_circulant import build_two_block_circulant_cnf, two_block_circulant_graph
from rre.verify import verify_graph


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m", type=int, default=22, help="block size; m=22 gives K44")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--conflict-budget", type=int, default=5_000_000)
    parser.add_argument("--drat-trim", type=Path)
    parser.add_argument("--proof-timeout-seconds", type=int, default=900)
    parser.add_argument("--keep-colour-complements", action="store_true")
    args = parser.parse_args()
    if args.m < 3 or args.conflict_budget < 1 or args.proof_timeout_seconds < 1:
        parser.error("m must be >= 3 and budgets must be positive")
    if args.drat_trim is not None and not args.drat_trim.is_file():
        parser.error("--drat-trim must point to an executable checker file")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    clauses, metadata = build_two_block_circulant_cnf(
        args.m, color_swap_breaking=not args.keep_colour_complements,
    )
    cnf = CNF(from_clauses=clauses)
    cnf_path = args.output_dir / "two-block-circulant.cnf"
    cnf.to_file(str(cnf_path))
    started = time.monotonic()
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.conf_budget(args.conflict_budget)
        result = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if result is True else None
        proof = solver.get_proof() if result is False else None
    elapsed = time.monotonic() - started

    summary: dict[str, Any] = {
        **metadata,
        "solver": "Glucose4",
        "solver_status": "SAT" if result is True else "UNSAT" if result is False else "UNKNOWN",
        "status": "inconclusive",
        "conflict_budget": args.conflict_budget,
        "solver_elapsed_seconds": elapsed,
        "cnf_path": cnf_path.name,
        "cnf_sha256": sha256_file(cnf_path),
        "interpretation": (
            "A verified K44 witness also gives a K43 witness by deleting any vertex. "
            "UNSAT excludes only this two-block circulant family, not all K44 colourings. "
            "UNKNOWN or a budget stop is inconclusive."
        ),
    }

    if model is not None:
        values = {abs(literal): literal > 0 for literal in model}
        assignment = {
            variable: values.get(variable, False)
            for variable in range(1, metadata["orbit_variables"] + 1)
        }
        graph = two_block_circulant_graph(args.m, assignment)
        verification = verify_graph(graph)
        if not verification["valid"]:
            raise RuntimeError("SAT model failed independent monochromatic-K5 verification")
        graph_path = args.output_dir / "witness-k44.json"
        write_json(graph_path, {
            "vertices": graph.n,
            "red_edges": graph.edges(),
            "graph_sha256": graph.digest(),
            "verification": verification,
            "orbit_assignment": {str(key): value for key, value in assignment.items()},
        })
        summary.update({
            "status": "witness_found",
            "witness_path": graph_path.name,
            "witness_sha256": sha256_file(graph_path),
            "graph_sha256": graph.digest(),
            "verification": verification,
        })
        if graph.n == 44:
            induced = [
                (u - 1, v - 1)
                for u, v in graph.edges()
                if u != 0 and v != 0
            ]
            from rre.graph import Graph

            graph43 = Graph.from_edges(43, induced)
            verification43 = verify_graph(graph43)
            if not verification43["valid"]:
                raise RuntimeError("induced K43 subgraph unexpectedly failed verification")
            summary["induced_k43"] = {
                "valid": True,
                "graph_sha256": graph43.digest(),
                "verification": verification43,
            }
    elif result is False:
        proof_path = args.output_dir / "two-block-circulant.drup"
        if proof:
            proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
            summary["proof_path"] = proof_path.name
            summary["proof_sha256"] = sha256_file(proof_path)
            if args.drat_trim is not None:
                check = verify_with_drat_trim(
                    cnf_path, proof_path, args.drat_trim,
                    timeout_seconds=args.proof_timeout_seconds,
                )
                summary["proof_check"] = check
                summary["status"] = (
                    "restricted_family_unsat_verified"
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
