"""Discover bounded Kempe-move K42 classes and test each against K43 SAT."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from rre.graph6 import decode_graph6_catalog, encode_graph6_extended
from rre.k42_moves import run_k42_kempe_discovery
from rre.sat_expansion import (
    build_extension_cnf,
    enumerate_extension_models,
    verify_drat_proof,
)
from rre.verify import verify_graph


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=500)
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--cycle-lengths", type=int, nargs="+", default=[4, 6, 8])
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--solver", default="glucose4")
    parser.add_argument("--drat-trim", default="drat-trim")
    parser.add_argument("--proof-timeout", type=int, default=900)
    args = parser.parse_args()

    raw_catalog = args.catalog.read_bytes()
    source_graphs = decode_graph6_catalog(raw_catalog)
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        parser.error("catalogue must contain verified K42 graph6 records")

    root = args.output_dir
    discovery_dir = root / "discovery"
    discovery = run_k42_kempe_discovery(
        source_graphs,
        discovery_dir,
        trials=args.trials,
        seed=args.seed,
        cycle_lengths=tuple(args.cycle_lengths),
        labelg=args.labelg,
    )
    candidate_path = discovery_dir / "new_k42_classes.graph6"
    candidates = (
        decode_graph6_catalog(candidate_path.read_bytes())
        if candidate_path.stat().st_size else ()
    )
    extension_dir = root / "k43_extensions"
    extension_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []

    for index, core in enumerate(candidates, start=1):
        if not verify_graph(core)["valid"]:
            raise RuntimeError(f"discovered K42 candidate {index} failed exact verification")
        formula_bytes = build_extension_cnf(core).dimacs()
        formula_path = extension_dir / f"k42_{index:04d}.cnf"
        formula_path.write_bytes(formula_bytes)
        result = enumerate_extension_models(
            core,
            solver_name=args.solver,
            max_unique_models=1,
            canonicalize=False,
            produce_proof=True,
        )
        record: dict[str, Any] = {
            "candidate_index": index,
            "k42_sha256": core.digest(),
            "status": result["status"],
            "formula_sha256": result["formula_sha256"],
            "formula_dimacs_sha256": _sha256(formula_bytes),
            "formula_path": str(formula_path.relative_to(root)),
            "solver": args.solver,
        }
        if result["status"] == "MODEL_LIMIT":
            models = result["models"]
            if not models or not verify_graph(models[0])["valid"]:
                raise RuntimeError("SAT extension model failed independent K5 validation")
            encoded = encode_graph6_extended(models[0])
            model_path = extension_dir / f"k43_candidate_{index:04d}.graph6"
            model_path.write_bytes(encoded + b"\n")
            record.update({
                "status": "SAT_WITNESS_VALIDATED",
                "k43_sha256": models[0].digest(),
                "k43_graph6_sha256": _sha256(model_path.read_bytes()),
                "independent_k5_validation": "PASS",
                "proof_status": "not_applicable",
            })
        elif result["status"] == "ENUMERATION_EXHAUSTIVE_UNVERIFIED":
            dimacs = result.get("dimacs")
            proof = result.get("proof")
            if not dimacs or not proof:
                record["proof_status"] = "missing_dimacs_or_proof"
            else:
                dimacs_path = formula_path
                dimacs_path.write_bytes(dimacs)
                proof_path = extension_dir / f"k42_{index:04d}.drat"
                dimacs_path.write_bytes(dimacs)
                proof_path.write_bytes(proof)
                checked = verify_drat_proof(
                    dimacs, proof, checker=args.drat_trim,
                    timeout_seconds=args.proof_timeout,
                )
                record.update({
                    "status": "UNSAT_PROOF_VERIFIED" if checked["verified"] else "UNSAT_UNVERIFIED",
                    "proof_status": "DRAT_TRIM_VERIFIED" if checked["verified"] else "DRAT_TRIM_REJECTED",
                    "dimacs_sha256": _sha256(dimacs),
                    "proof_sha256": _sha256(proof),
                    "checker": checked["checker"],
                    "checker_returncode": checked["returncode"],
                    "checker_output_tail": checked["output_tail"],
                })
        else:
            record["proof_status"] = result.get("proof_status", "inconclusive")
        records.append(record)

    (root / "candidate_extension_results.json").write_text(
        json.dumps(records, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    manifest = {
        "schema": "rre.kempe-k42-k43-campaign/v1",
        "catalogue_sha256": _sha256(raw_catalog),
        "source_graph_count": len(source_graphs),
        "discovery": discovery,
        "candidate_extension_results_sha256": _sha256(
            (root / "candidate_extension_results.json").read_bytes()
        ),
        "candidate_count": len(candidates),
        "seed": args.seed,
        "trials": args.trials,
        "cycle_lengths": args.cycle_lengths,
        "solver": args.solver,
        "drat_trim": args.drat_trim,
        "scope": (
            "Bounded Kempe-cycle discovery and fixed-core one-vertex SAT tests only. "
            "SAT witnesses are independently K5-checked; UNSAT is elevated only after "
            "external DRAT-trim verification. No zero-yield or UNKNOWN result is a "
            "global nonexistence proof."
        ),
    }
    (root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "candidate_count": len(candidates),
        "results": records,
        "manifest_sha256": _sha256((root / "manifest.json").read_bytes()),
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
