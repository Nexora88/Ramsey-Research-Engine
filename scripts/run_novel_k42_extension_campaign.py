"""Search for new K42 cores, then test each for a verified K43 extension.

This deliberately avoids assuming the supplied McKay catalogue is complete:
new K42 candidates are generated independently by incremental annealing,
canonicalized against the supplied catalogue, and only then sent to the
exact fixed-core SAT extension encoding. UNSAT is terminal only after both
RRE's DRUP checker and external DRAT-trim accept the proof.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any


from rre.discovery import run_incremental_annealing_search
from rre.extension import (
    build_extension_cnf,
    load_mckay_cores,
    write_extension_dimacs,
)
from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.graph6 import decode_graph6_catalog, encode_graph6_extended
from rre.proof import verify_drup
from rre.verify import verify_graph


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_extension_model(core: Graph, formula: Any, model: list[int]) -> Graph:
    """Reconstruct and independently verify a SAT model for a fixed core."""
    assignment = {index: False for index in range(1, formula.variable_count + 1)}
    assignment.update({
        abs(literal): literal > 0
        for literal in model
        if abs(literal) <= formula.variable_count
    })
    if not all(
        any(assignment[abs(literal)] == (literal > 0) for literal in clause)
        for clause in formula.clauses
    ):
        raise RuntimeError("SAT model does not satisfy its recorded extension CNF")
    red_edges = list(core.edges())
    red_edges.extend(
        (vertex, core.n)
        for vertex in range(core.n)
        if assignment[vertex + 1]
    )
    extended = Graph.from_edges(core.n + 1, red_edges)
    result = verify_graph(extended)
    if not result["valid"]:
        raise RuntimeError("SAT model failed independent exact monochromatic-K5 validation")
    return extended


def test_candidate(core: Graph, output: Path, checker: str, proof_timeout: int) -> dict[str, Any]:
    """Solve one exact extension CNF and archive a model or proof evidence."""
    if core.n != 42 or not verify_graph(core)["valid"]:
        raise ValueError("candidate must be an independently verified K5-free K42")
    digest = core.digest()
    work = output / digest
    work.mkdir(parents=True, exist_ok=True)
    from pysat.solvers import Glucose4

    formula = build_extension_cnf(core, neighborhood_bounds=False)
    cnf_path = work / "extension.cnf"
    with cnf_path.open("w", encoding="ascii", newline="\n") as stream:
        write_extension_dimacs(formula, stream)

    with Glucose4(with_proof=True) as solver:
        solver.append_formula(list(formula.clauses))
        answer = solver.solve()
        model = solver.get_model() if answer is True else None
        proof_lines = solver.get_proof() if answer is False else None

    record: dict[str, Any] = {
        "core_sha256": digest,
        "status": "unknown" if answer is None else ("sat" if answer else "unsat"),
        "edge_variables": len(formula.variables),
        "auxiliary_variables": formula.auxiliary_variable_count,
        "clauses": formula.clause_count,
        "red_k4": formula.red_k4_count,
        "blue_k4": formula.blue_k4_count,
        "formula_sha256": sha256_file(cnf_path),
        "proof_verified": False,
        "scope": "one-vertex extension of this exact labelled K42 candidate",
    }

    if model is not None:
        extended = verify_extension_model(core, formula, model)
        witness = {
            "order": extended.n,
            "graph_sha256": extended.digest(),
            "graph6": encode_graph6_extended(extended).decode("ascii"),
            "red_edges": [list(edge) for edge in extended.edges()],
            "independent_k5_validation": "passed",
            "meaning": "verified K43 K5-free two-colouring; implies R(5,5) > 43",
        }
        (work / "verified-k43-witness.json").write_text(
            json.dumps(witness, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        record["verified_k43_witness"] = witness
        record["proof_verified"] = None
    elif answer is False:
        if proof_lines:
            proof_path = work / "extension.drup"
            proof_path.write_text("\n".join(proof_lines) + "\n", encoding="ascii")
            internal_ok, internal_message = verify_drup(
                formula.clauses, proof_lines, variable_count=formula.variable_count
            )
            record["internal_drup"] = {"verified": internal_ok, "message": internal_message}
            if internal_ok:
                external = verify_with_drat_trim(
                    cnf_path, proof_path, checker, timeout_seconds=proof_timeout
                )
                record["external_drat_trim"] = external
                record["proof_verified"] = bool(external.get("verified"))
            record["proof_sha256"] = sha256_file(proof_path)
        else:
            record["proof_failure_reason"] = "solver returned UNSAT without an exportable proof"
        record["status"] = "unsat_proof_verified" if record["proof_verified"] else "unsat_unverified"
    (work / "manifest.json").write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--iterations-per-stage", type=int, default=150_000)
    parser.add_argument("--max-retries-per-stage", type=int, default=2)
    parser.add_argument("--time-budget-seconds", type=int, default=19_800)
    parser.add_argument("--seed", type=int, default=20261224)
    parser.add_argument("--drat-trim-checker", required=True)
    parser.add_argument("--proof-timeout-seconds", type=int, default=1800)
    args = parser.parse_args()
    if min(args.attempts, args.iterations_per_stage, args.time_budget_seconds,
           args.proof_timeout_seconds) < 1 or args.max_retries_per_stage < 0:
        parser.error("budgets must be positive and retries non-negative")

    root = args.output_dir
    root.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    known = load_mckay_cores(args.catalog)
    annealing = run_incremental_annealing_search(
        known,
        root / "independent-k42-generation",
        attempts=args.attempts,
        iterations_per_stage=args.iterations_per_stage,
        seed=args.seed,
        max_retries_per_stage=args.max_retries_per_stage,
        time_budget_seconds=args.time_budget_seconds,
        allow_colour_swap=True,
        resume=False,
    )

    candidate_path = root / "independent-k42-generation" / "accepted_42.graph6"
    candidates = decode_graph6_catalog(candidate_path.read_bytes()) if candidate_path.exists() else []
    records: list[dict[str, Any]] = []
    witness_found = False
    for index, core in enumerate(candidates, start=1):
        result = test_candidate(core, root / "fixed-core-extensions", args.drat_trim_checker,
                                args.proof_timeout_seconds)
        result["candidate_index"] = index
        records.append(result)
        if result.get("verified_k43_witness"):
            witness_found = True
            break

    summary = {
        "schema": "rre.novel-k42-fixed-extension-campaign/v1",
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "source_catalog_records": len(known),
        "annealing_search": annealing,
        "new_k42_candidates_generated": len(candidates),
        "new_k42_candidates_sat_tested": len(records),
        "verified_k43_witness_found": witness_found,
        "verified_unsat_candidate_extensions": sum(
            item["status"] == "unsat_proof_verified" for item in records
        ),
        "inconclusive_candidate_extensions": sum(
            item["status"] in ("unknown", "unsat_unverified") for item in records
        ),
        "candidate_results": records,
        "interpretation": (
            "This explores only the independently generated K42 candidates in this run. "
            "A verified K43 witness is decisive; verified UNSAT excludes only the "
            "specific candidate core. No finite search failure proves global nonexistence."
        ),
    }
    summary_path = root / "campaign-summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")
    hashes = {
        str(path.relative_to(root)): sha256_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name != "SHA256SUMS.txt"
    }
    (root / "SHA256SUMS.txt").write_text(
        "".join(f"{digest}  {name}\n" for name, digest in sorted(hashes.items())),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
