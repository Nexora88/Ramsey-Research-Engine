"""Build and solve the exact complement-of-union repair-region coverage query."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from pysat.solvers import Glucose4

from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.repair_coverage import (
    RepairRegion,
    build_uncovered_k5_free_cnf,
    graph_from_model,
    is_k5_free,
)
from scripts.run_k43_multicandidate_repair import (
    build_repair_cnf,
    monochromatic_k5s,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_regions(
    manifest_path: Path,
    checker: Path,
    work: Path,
    artifact_dir: Path | None = None,
) -> tuple[int, list[RepairRegion], list[dict[str, Any]]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_summary = manifest.get("schema") == "rre.k43.multicandidate-hitting-set-repair"
    if not source_summary and manifest.get("schema") != "rre.repair-region-manifest/v1":
        raise ValueError("unsupported repair-region manifest schema")
    if source_summary and artifact_dir is None:
        raise ValueError("artifact_dir is required when importing a multi-candidate campaign summary")
    n = 43 if source_summary else manifest.get("order")
    if type(n) is not int or n < 5:
        raise ValueError("manifest order must be an integer >= 5")
    if source_summary:
        entries = [
            (index, entry)
            for index, entry in enumerate(manifest.get("candidates", []), start=1)
            if entry.get("status") == "restricted_neighbourhood_unsat_verified"
        ]
    else:
        entries = [(index, entry) for index, entry in enumerate(manifest.get("regions", []), start=1)]
    if not entries:
        raise ValueError("manifest must contain at least one proof-bearing region")

    regions: list[RepairRegion] = []
    audits: list[dict[str, Any]] = []
    for index, entry in entries:
        name = str(entry.get("candidate", entry.get("id", f"region-{index:04d}")))
        edge_field = "red_edges" if source_summary else "source_red_edges"
        graph = Graph.from_edges(n, [tuple(edge) for edge in entry[edge_field]])
        repair = entry.get("repair", {})
        movable_vertices = repair.get("movable_vertices", entry.get("movable_vertices", []))
        region = RepairRegion(graph, tuple(movable_vertices))
        expected_digest = entry.get("graph_sha256", entry.get("source_graph_sha256"))
        if graph.digest() != expected_digest:
            raise ValueError(f"{name}: source graph digest mismatch")
        if source_summary:
            assert artifact_dir is not None
            candidate_dir = artifact_dir / f"candidate-{index:02d}"
            local_cnf = candidate_dir / "repair.cnf"
            local_proof = candidate_dir / "repair.drup"
        else:
            local_cnf = Path(entry["local_cnf"])
            local_proof = Path(entry["local_proof"])
        if not local_cnf.is_file() or not local_proof.is_file():
            raise FileNotFoundError(f"{name}: local CNF and proof files are required")

        # Rebuild the exact candidate-local formula from the declared graph and movable set.
        rebuilt_dir = work / "rebuilt-local" / name
        _rebuilt, _, _ = build_repair_cnf(
            graph, list(region.movable_vertices), monochromatic_k5s(graph), rebuilt_dir
        )
        rebuilt_path = rebuilt_dir / "repair.cnf"
        rebuilt_hash = sha256(rebuilt_path)
        supplied_hash = sha256(local_cnf)
        if rebuilt_hash != supplied_hash:
            raise ValueError(
                f"{name}: local CNF is not byte-identical to the reconstructed region "
                f"({supplied_hash} != {rebuilt_hash})"
            )
        proof_check = verify_with_drat_trim(
            local_cnf, local_proof, checker, timeout_seconds=3600
        )
        if not proof_check["verified"]:
            raise ValueError(f"{name}: local DRAT-trim proof was not verified")
        regions.append(region)
        audits.append({
            "id": name,
            "source_graph_sha256": graph.digest(),
            "movable_vertices": list(region.movable_vertices),
            "frozen_edge_count": len(region.fixed_edges),
            "local_cnf_sha256": supplied_hash,
            "local_cnf_rebuild_match": True,
            "local_proof_sha256": sha256(local_proof),
            "local_drat_trim": proof_check,
        })
    return n, regions, audits


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--drat-trim", type=Path, required=True)
    parser.add_argument("--conflict-budget", type=int, default=100_000_000)
    parser.add_argument("--proof-timeout-seconds", type=int, default=7200)
    args = parser.parse_args()
    if args.conflict_budget < 1 or args.proof_timeout_seconds < 1:
        parser.error("budgets must be positive")

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    n, regions, local_audits = load_regions(
        args.manifest, args.drat_trim, output / "validation", args.artifact_dir
    )
    cnf = build_uncovered_k5_free_cnf(n, regions)
    cnf_path = output / "uncovered-k5-free.cnf"
    cnf.to_file(str(cnf_path))

    result: dict[str, Any] = {
        "schema": "rre.overlapping-repair-region-coverage/v1",
        "order": n,
        "region_count": len(regions),
        "region_audits": local_audits,
        "edge_variables": n * (n - 1) // 2,
        "coverage_cnf_variables": cnf.nv,
        "coverage_cnf_clauses": len(cnf.clauses),
        "coverage_cnf_sha256": sha256(cnf_path),
        "conflict_budget": args.conflict_budget,
        "status": "running",
        "interpretation": (
            "UNSAT means every K5-free labelled colouring lies in at least one listed region. "
            "SAT means the returned model is an explicit K5-free colouring outside all regions. "
            "This conclusion is only as broad as the exact region manifest."
        ),
    }
    proof_path = output / "uncovered-k5-free.drup"
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.conf_budget(args.conflict_budget)
        answer = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if answer is True else None
        proof = solver.get_proof() if answer is False else None

    if answer is True and model is not None:
        witness = graph_from_model(n, model)
        if not is_k5_free(witness):
            raise RuntimeError("SAT model failed independent exact K5-free validation")
        if any(region.contains(witness) for region in regions):
            raise RuntimeError("SAT model unexpectedly belongs to a covered region")
        witness_path = output / "uncovered-witness.graph.json"
        witness_path.write_text(json.dumps({
            "order": n, "red_edges": witness.edges(),
            "graph_sha256": witness.digest(),
            "k5_free_verified": True,
            "outside_all_regions": True,
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        result.update({
            "status": "uncovered_k5_free_witness",
            "witness_path": witness_path.name,
            "witness_sha256": sha256(witness_path),
        })
    elif answer is False and proof:
        proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
        proof_check = verify_with_drat_trim(
            cnf_path, proof_path, args.drat_trim,
            timeout_seconds=args.proof_timeout_seconds,
        )
        result.update({
            "status": "coverage_unsat_verified" if proof_check["verified"] else "unsat_unverified",
            "coverage_proof_sha256": sha256(proof_path),
            "global_drat_trim": proof_check,
        })
    else:
        result["status"] = "unknown"
        result["interpretation"] += " Solver budget ended without SAT/UNSAT."
    result_path = output / "coverage-result.json"
    result_path.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest_lines = [
        f"{sha256(path)}  {path.relative_to(output).as_posix()}\n"
        for path in sorted(output.rglob("*"))
        if path.is_file() and path.name != "SHA256SUMS.txt"
    ]
    (output / "SHA256SUMS.txt").write_text("".join(manifest_lines), encoding="ascii")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
