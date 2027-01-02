"""Run Gauthier, edge-gluing, exhaustive Kempe-cycle and K43 proof audits on K42 records.

Coverage is relative to the supplied, provenance-checked McKay catalogue. The
primary Gauthier K43 split is not misapplied to K42: this campaign runs the
secondary R(5,5)->R(4,5)+R(5,4) neighbourhood split at every K42 root.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from rre.catalog_audit import encode_graph6
from rre.extension import load_mckay_cores
from rre.gauthier import split_ramsey_type_vertex
from rre.gluing import audit_edge_gluing_space
from rre.graph import Graph
from rre.k42_moves import (
    apply_kempe_cycle_switch,
    enumerate_alternating_cycles,
)
from rre.verify import verify_graph
from scripts.run_novel_k42_extension_campaign import test_candidate


def induced(graph: Graph, labels: tuple[int, ...]) -> Graph:
    edges = [
        (i, j)
        for i, u in enumerate(labels)
        for j in range(i + 1, len(labels))
        if graph.adjacency[u] & (1 << labels[j])
    ]
    return Graph.from_edges(len(labels), edges)


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def gauthier_secondary_audit(graph: Graph) -> dict[str, Any]:
    roots = []
    for root in range(graph.n):
        split = split_ramsey_type_vertex(graph, root, 5, 5)
        roots.append({
            "root": root,
            "red_degree": len(split.red_labels),
            "blue_degree": len(split.blue_labels),
            "red_piece_order": split.red_piece.n,
            "blue_piece_order": split.blue_piece.n,
            "red_piece_type": list(split.red_piece_type),
            "blue_piece_type": list(split.blue_piece_type),
            "valid": split.valid,
            "red_piece_sha256": split.red_piece.digest(),
            "blue_piece_sha256": split.blue_piece.digest(),
        })
    payload = {
        "schema": "rre.gauthier-k42-secondary-split/v1",
        "candidate_sha256": graph.digest(),
        "expected_roots": graph.n,
        "roots_visited": len(roots),
        "expected_piece_checks": 2 * graph.n,
        "piece_checks": 2 * len(roots),
        "valid_roots": sum(row["valid"] for row in roots),
        "coverage_complete": len(roots) == graph.n and all(row["valid"] for row in roots),
        "roots": roots,
        "scope": "All labelled roots of this K42; exact R(4,5)/R(5,4) secondary neighbourhood constraints.",
    }
    payload["certificate_sha256"] = sha256_bytes(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    )
    return payload


def angeltveit_mckay_gluing_audit(graph: Graph) -> dict[str, Any]:
    # Two actual induced K40 subgraphs of the same K42 share 38 labelled vertices.
    # The 2x2 cross block has exactly four free edges, hence all 16 assignments
    # are small enough to enumerate without sampling.
    left = induced(graph, tuple(range(40)))
    right = induced(graph, tuple(range(38)) + (40, 41))
    overlap = 38
    free_edges = (left.n - overlap) * (right.n - overlap)
    expected_assignments = 1 << free_edges
    audit = audit_edge_gluing_space(
        left, right, overlap, max_free_edges=free_edges
    )
    payload = {
        "schema": "rre.angeltveit-mckay-k42-edge-gluing/v1",
        "candidate_sha256": graph.digest(),
        "left_sha256": left.digest(),
        "right_sha256": right.digest(),
        "left_order": left.n,
        "right_order": right.n,
        "overlap_size": overlap,
        "left_exclusive": left.n - overlap,
        "right_exclusive": right.n - overlap,
        "free_edge_count": free_edges,
        "total_assignments": audit["total_assignments"],
        "assignments_evaluated": audit["assignments_evaluated"],
        "valid_k5_free_gluings": audit["valid_k5_free_gluings"],
        "rejected_assignments": audit["rejected_assignments"],
        "valid_gluing_sha256": audit["valid_graph_sha256"],
        "assignment_transcript_sha256": audit["assignment_transcript_sha256"],
        "coverage_complete": audit["coverage_complete"] and audit["assignments_evaluated"] == expected_assignments,
        "enumerator": "rre.gluing.audit_edge_gluing_space exhaustive integer range(2**free_edge_count)",
        "scope": "All cross-edge assignments for this labelled 38-vertex overlap and these two induced K40 pieces.",
    }
    payload["certificate_sha256"] = sha256_bytes(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    )
    return payload


def cycle_audit(graph: Graph, lengths: tuple[int, ...]) -> tuple[dict[str, Any], dict[str, Graph]]:
    records = []
    novel: dict[str, Graph] = {}
    for length in lengths:
        cycles, report = enumerate_alternating_cycles(graph, length)
        stream = hashlib.sha256()
        valid_switches = 0
        invalid_switches = 0
        for cycle in cycles:
            stream.update((",".join(map(str, cycle)) + "\n").encode("ascii"))
            changed = apply_kempe_cycle_switch(graph, cycle)
            if verify_graph(changed)["valid"]:
                valid_switches += 1
                digest = changed.digest()
                if digest != graph.digest():
                    novel.setdefault(digest, changed)
            else:
                invalid_switches += 1
        records.append({
            "length": length,
            "enumerated_cycles": len(cycles),
            "dfs_report": report,
            "valid_switches": valid_switches,
            "rejected_switches": invalid_switches,
            "cycle_stream_sha256": stream.hexdigest(),
            "cycle_enumeration_complete": bool(report.get("exhaustive")),
        })
    return {
        "schema": "rre.k42-exhaustive-kempe-cycle-audit/v1",
        "candidate_sha256": graph.digest(),
        "lengths": records,
        "all_requested_lengths_complete": all(row["cycle_enumeration_complete"] for row in records),
        "scope": "All alternating simple cycles of the requested lengths in this labelled K42; switch results exact-verified.",
    }, novel


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=328)
    parser.add_argument("--cycle-lengths", type=int, nargs="+", default=[6, 8])
    parser.add_argument("--drat-trim-checker", type=Path, required=True)
    parser.add_argument("--proof-timeout-seconds", type=int, default=1800)
    args = parser.parse_args()
    if not 1 <= args.limit <= 328:
        parser.error("limit must be in [1, 328]")
    if set(args.cycle_lengths) != {6, 8}:
        parser.error("the campaign requires both 6- and 8-cycles")
    if args.proof_timeout_seconds < 1:
        parser.error("proof timeout must be positive")

    started = time.monotonic()
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    catalog = load_mckay_cores(args.catalog)
    per_candidate = []
    discovered: dict[str, Graph] = {}
    for index, graph in enumerate(catalog[:args.limit], start=1):
        if graph.n != 42 or not verify_graph(graph)["valid"]:
            raise RuntimeError(f"catalogue candidate {index} failed independent K42 validation")
        gauthier = gauthier_secondary_audit(graph)
        gluing = angeltveit_mckay_gluing_audit(graph)
        cycles, novel = cycle_audit(graph, tuple(args.cycle_lengths))
        discovered.update(novel)
        per_candidate.append({
            "catalogue_index": index,
            "candidate_sha256": graph.digest(),
            "gauthier_secondary_split": gauthier,
            "angeltveit_mckay_gluing": gluing,
            "kempe_cycles": cycles,
            "candidate_exact_validation": "passed",
        })
        # Checkpoint after every source graph so a long exhaustive run is auditable.
        checkpoint = {
            "schema": "rre.k42-decomposition-gluing-cycle-checkpoint/v1",
            "catalogue_records_requested": args.limit,
            "catalogue_records_completed": index,
            "records": per_candidate,
            "discovered_candidate_sha256": sorted(discovered),
        }
        (output / "checkpoint.json").write_text(
            json.dumps(checkpoint, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    candidate_path = output / "kempe_valid_candidates.graph6"
    candidate_path.write_text(
        "".join(encode_graph6(graph).decode("ascii") + "\n"
                for _, graph in sorted(discovered.items())),
        encoding="ascii",
    )
    extension_results = []
    for index, (digest, graph) in enumerate(sorted(discovered.items()), start=1):
        result = test_candidate(
            graph, output / "k43-extension-proofs",
            str(args.drat_trim_checker), args.proof_timeout_seconds,
        )
        result["candidate_index"] = index
        extension_results.append(result)

    summary = {
        "schema": "rre.k42-structural-and-k43-extension-campaign/v1",
        "catalogue_records_available": len(catalog),
        "catalogue_records_requested": args.limit,
        "catalogue_records_completed": len(per_candidate),
        "gauthier_root_splits_checked": sum(
            item["gauthier_secondary_split"]["roots_visited"] for item in per_candidate
        ),
        "gauthier_piece_checks": sum(
            item["gauthier_secondary_split"]["piece_checks"] for item in per_candidate
        ),
        "gauthier_complete_candidates": sum(
            item["gauthier_secondary_split"]["coverage_complete"] for item in per_candidate
        ),
        "gluing_assignment_spaces_checked": len(per_candidate),
        "gluing_total_assignments": sum(
            item["angeltveit_mckay_gluing"]["assignments_evaluated"] for item in per_candidate
        ),
        "gluing_complete_candidates": sum(
            item["angeltveit_mckay_gluing"]["coverage_complete"] for item in per_candidate
        ),
        "cycle_lengths": args.cycle_lengths,
        "cycles_by_length": {
            str(length): sum(
                next(row for row in item["kempe_cycles"]["lengths"] if row["length"] == length)["enumerated_cycles"]
                for item in per_candidate
            ) for length in args.cycle_lengths
        },
        "cycle_enumeration_complete_candidates": sum(
            item["kempe_cycles"]["all_requested_lengths_complete"] for item in per_candidate
        ),
        "new_labelled_k42_candidates": len(discovered),
        "new_candidates_sat_tested": len(extension_results),
        "verified_k43_witnesses": sum(bool(item.get("verified_k43_witness")) for item in extension_results),
        "verified_unsat_drat_proofs": sum(
            item.get("status") == "unsat_proof_verified" for item in extension_results
        ),
        "inconclusive_extensions": sum(
            item.get("status") in {"unknown", "unsat_unverified"} for item in extension_results
        ),
        "extension_results": extension_results,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "scope": (
            "All claims are relative to the supplied provenance-checked McKay K42 catalogue "
            "and the exact labelled gluing spaces described per record. This is not a complete "
            "classification of all K42 graphs or a global R(5,5) proof."
        ),
    }
    (output / "candidate-audits.json").write_text(
        json.dumps(per_candidate, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output / "campaign-summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = []
    for path in sorted(output.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            manifest.append(f"{sha256_bytes(path.read_bytes())}  {path.relative_to(output).as_posix()}\n")
    (output / "SHA256SUMS.txt").write_text("".join(manifest), encoding="ascii")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
