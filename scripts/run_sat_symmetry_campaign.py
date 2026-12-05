"""Run paired unrestricted/reduced Glucose4 experiments with independent checks."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.solvers import run_pysat
from rre.verify import verify_graph


def sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_variant(vertices: int, root: Path, checker: Path, budget: int,
                symmetry_breaking: bool, proof_timeout: float) -> dict[str, Any]:
    label = "symmetry-on" if symmetry_breaking else "symmetry-off"
    output = root / label
    metrics = run_pysat(
        vertices, output, conflict_budget=budget,
        symmetry_breaking=symmetry_breaking,
    )
    cnf = output / f"r55-{vertices}.cnf"
    model = output / f"r55-{vertices}.model.json"
    proof = output / f"r55-{vertices}.drup"
    independent_model_check: dict[str, Any] | None = None
    external_proof_check: dict[str, Any] | None = None

    if metrics.status == "sat":
        payload = json.loads(model.read_text(encoding="utf-8"))
        graph = Graph.from_edges(vertices, payload["red_edges"])
        independent_model_check = verify_graph(graph)
        if not independent_model_check["valid"]:
            raise RuntimeError(f"{label}: independent graph verification rejected SAT model")
        if graph.digest() != payload["graph_sha256"]:
            raise RuntimeError(f"{label}: model graph hash mismatch")
    elif metrics.status == "unsat":
        if not proof.is_file():
            raise RuntimeError(f"{label}: UNSAT returned without a DRUP proof")
        external_proof_check = verify_with_drat_trim(
            cnf, proof, checker, timeout_seconds=proof_timeout,
        )
        if not external_proof_check["verified"]:
            raise RuntimeError(f"{label}: external DRAT-trim did not verify the proof")

    return {
        "encoding": label,
        "vertices": vertices,
        "symmetry_breaking": symmetry_breaking,
        "status": metrics.status,
        "elapsed_seconds": metrics.elapsed_seconds,
        "peak_rss_bytes": metrics.peak_rss_bytes,
        "variables": metrics.variables,
        "clauses": metrics.clauses,
        "formula_sha256": metrics.formula_sha256,
        "model_sha256": sha256(model),
        "proof_sha256": sha256(proof),
        "internal_proof_verified": metrics.proof_verified,
        "independent_model_check": independent_model_check,
        "external_drat_trim_check": external_proof_check,
        "interpretation": (
            "SAT model independently graph-verified."
            if metrics.status == "sat" else
            "UNSAT proof independently accepted by DRAT-trim."
            if external_proof_check and external_proof_check["verified"] else
            "UNKNOWN or inconclusive; no mathematical conclusion."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vertices", type=int, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--checker", type=Path, required=True)
    parser.add_argument("--conflict-budget", type=int, default=10_000_000)
    parser.add_argument("--proof-timeout-seconds", type=float, default=1800.0)
    args = parser.parse_args()
    if args.vertices < 5 or args.conflict_budget < 0:
        parser.error("vertices must be >= 5 and conflict budget non-negative")
    if not args.checker.is_file():
        parser.error("DRAT-trim checker does not exist")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    variants = []
    for symmetry in (False, True):
        variants.append(run_variant(
            args.vertices, args.output_dir, args.checker,
            args.conflict_budget, symmetry, args.proof_timeout_seconds,
        ))

    payload = {
        "schema": "rre.sat-symmetry-comparison",
        "schema_version": 1,
        "vertices": args.vertices,
        "source_revision": subprocess.run(
            ["git", "rev-parse", "HEAD"], check=True, capture_output=True,
            text=True, timeout=5,
        ).stdout.strip(),
        "environment": {
            "platform": platform.platform(),
            "python": platform.python_version(),
        },
        "configuration": {
            "solver": "Glucose4",
            "conflict_budget_per_variant": args.conflict_budget,
            "threads": 1,
            "proof_timeout_seconds": args.proof_timeout_seconds,
        },
        "variants": variants,
        "comparison": {
            "both_definitive": all(v["status"] in {"sat", "unsat"} for v in variants),
            "same_status": variants[0]["status"] == variants[1]["status"],
            "speedup_symmetry_over_baseline": (
                variants[0]["elapsed_seconds"] / variants[1]["elapsed_seconds"]
                if variants[1]["elapsed_seconds"] > 0 else None
            ),
            "interpretation": (
                "Compare only runs with identical solver/build/budget settings. "
                "UNKNOWN is inconclusive. SAT models are independently graph-checked; "
                "UNSAT is accepted only with external DRAT-trim verification. "
                "Symmetry-reduced UNSAT alone is not a global proof unless the "
                "symmetry reduction is proven satisfiability-preserving."
            ),
        },
    }
    path = args.output_dir / "symmetry-comparison.manifest.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
