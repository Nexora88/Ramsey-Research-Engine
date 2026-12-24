"""Resumable inside-out K5-free growth campaign from small induced cores.

The SQLite database is the source of truth. Every extension-mask interval is
committed before the next batch; reruns reopen the same database and continue
from the recorded next_mask. A bounded beam is discovery-only and never
produces a completeness claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path
from typing import Any

from rre.graph6 import decode_graph6_catalog, encode_graph6_extended
from rre.inside_out import FrontierStore, run_inside_out_layers, sample_induced_seeds
from rre.verify import find_monochromatic_k5

EXPECTED_CATALOG_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"
EXPECTED_RECORDS = 328


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value: Any) -> bytes:
    data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode("utf-8")
    path.write_bytes(data)
    return data


def load_and_validate_catalog(path: Path):
    raw = path.read_bytes()
    digest = sha256_bytes(raw)
    if digest != EXPECTED_CATALOG_SHA256:
        raise SystemExit(f"pinned McKay catalog SHA-256 mismatch: {digest}")
    graphs = decode_graph6_catalog(raw)
    if len(graphs) != EXPECTED_RECORDS or any(graph.n != 42 for graph in graphs):
        raise SystemExit("pinned catalog must contain exactly 328 order-42 graphs")
    for index, graph in enumerate(graphs):
        witness = find_monochromatic_k5(graph)
        if witness is not None:
            raise SystemExit(
                f"source core {index} failed independent K5 validation: {witness}"
            )
    return graphs, digest


def find_verified_k43_witnesses(store: FrontierStore) -> list[dict[str, Any]]:
    """Recheck every stored K43 representative with the independent verifier."""
    witnesses: list[dict[str, Any]] = []
    for graph in store.get_frontier(43):
        if graph.n != 43:
            raise RuntimeError(
                f"frontier layer 43 contains an order-{graph.n} graph; refusing witness claim"
            )
        obstruction = find_monochromatic_k5(graph)
        if obstruction is None:
            witnesses.append({
                "graph_sha256": graph.digest(),
                "graph6": encode_graph6_extended(graph).decode("ascii"),
                "order": graph.n,
                "independent_k5_validation": "passed",
                "meaning": "verified K43 K5-free two-colouring; implies R(5,5) > 43",
            })
    return witnesses


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default="data/mckay_r55_42some.graph6")
    parser.add_argument("--seed-order", type=int, default=22)
    parser.add_argument("--samples-per-source", type=int, default=2)
    parser.add_argument("--random-seed", type=int, default=552026)
    parser.add_argument("--target-order", type=int, default=43)
    parser.add_argument("--beam-width", type=int, default=256)
    parser.add_argument("--max-total-masks-per-layer", type=int, default=50000)
    parser.add_argument("--max-masks-per-source", type=int, default=2048)
    parser.add_argument("--canonical-batch-size", type=int, default=64)
    parser.add_argument("--max-seconds", type=int, default=19800)
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    if args.seed_order < 5 or args.seed_order > 26:
        raise SystemExit("--seed-order must be between 5 and 26 for this catalog workflow")
    if args.target_order != 43:
        raise SystemExit("this campaign is intentionally scoped to target order 43")
    for name in ("beam_width", "max_total_masks_per_layer", "max_masks_per_source",
                 "canonical_batch_size", "max_seconds"):
        if getattr(args, name) < 1:
            raise SystemExit(f"--{name.replace('_', '-')} must be positive")

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    db_path = output / "inside-out-frontier.sqlite"
    report_path = output / "run-history.jsonl"
    config_path = output / "campaign-config.json"
    config = {
        "schema_version": 1,
        "catalog_sha256": EXPECTED_CATALOG_SHA256,
        "seed_order": args.seed_order,
        "samples_per_source": args.samples_per_source,
        "random_seed": args.random_seed,
        "target_order": args.target_order,
        "canonicalizer": args.labelg,
        "colour_policy": "swap",
        "growth_rule": "enumerate both red and blue incidences for each new vertex",
    }
    if config_path.exists():
        previous = json.loads(config_path.read_text(encoding="utf-8"))
        if previous != config:
            raise SystemExit(
                "resume configuration mismatch; use the original seed/catalog/"
                "target/canonicalizer settings or a fresh output directory"
            )
    else:
        write_json(config_path, config)

    sources, _catalog_hash = load_and_validate_catalog(Path(args.catalog))
    seeds = sample_induced_seeds(
        sources,
        seed_order=args.seed_order,
        samples_per_source=args.samples_per_source,
        random_seed=args.random_seed,
    )
    if not seeds:
        raise SystemExit("seed extraction returned no valid K5-free seeds")

    start_time = time.monotonic()
    deadline = start_time + args.max_seconds
    run_records: list[dict[str, Any]] = []
    final_status = "time_budget_exhausted"
    with FrontierStore(db_path, colour_policy="swap") as store:
        # Repair checkpoints produced by the initial layer-indexing bug. The old
        # runner stored K(seed_order+1) children under layer 43 and advanced
        # their source cursors; discard those mislabeled states and restart the
        # affected 43-target cursors so no early extension masks are skipped.
        mismatch_row = store._db.execute(
            "SELECT COUNT(*) FROM states WHERE layer != graph_order"
        ).fetchone()
        if mismatch_row is not None and int(mismatch_row[0]) > 0:
            with store._db:
                store._db.execute("DELETE FROM states WHERE layer != graph_order")
                store._db.execute("DELETE FROM duplicates WHERE layer = 43")
                store._db.execute("DELETE FROM progress WHERE target_order = 43")
            stale_witness_file = output / "verified-k43-witnesses.json"
            if stale_witness_file.exists():
                stale_witness_file.unlink()

        # Idempotent: canonical state keys suppress repeats if a previous run
        # stopped part-way through seed registration.
        seed_counts = store.add_seed_records(
            seeds,
            canonical_batch_size=args.canonical_batch_size,
            executable=args.labelg,
        )
        iteration = 0
        while time.monotonic() < deadline:
            iteration += 1
            report = run_inside_out_layers(
                store,
                seed_order=args.seed_order,
                target_order=args.target_order,
                red_degree_bounds=None,
                max_total_masks_per_layer=args.max_total_masks_per_layer,
                max_masks_per_source=args.max_masks_per_source,
                canonical_batch_size=args.canonical_batch_size,
                beam_width=args.beam_width,
                executable=args.labelg,
            )
            witnesses = find_verified_k43_witnesses(store)
            record = {
                "iteration": iteration,
                "unix_time": int(time.time()),
                "elapsed_seconds": round(time.monotonic() - start_time, 3),
                "layer_report": report,
                "stored_frontier_counts": {
                    str(order): store.state_count(order)
                    for order in range(args.seed_order, args.target_order + 1)
                },
                "verified_k43_witness_count": len(witnesses),
            }
            run_records.append(record)
            with report_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, sort_keys=True) + "\n")
                stream.flush()

            if witnesses:
                write_json(output / "verified-k43-witnesses.json", witnesses)
                final_status = "verified_k43_witness_found"
                break
            if report.get("status") in (
                "frontier_empty",
                "layered_search_completed_for_stored_frontiers",
                "heuristic_beam_search_completed",
            ):
                final_status = str(report["status"])
                break
            # budget_exhausted is expected: rerun the same layer immediately;
            # SQLite mask cursors advance, so completed intervals are skipped.

        store._db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        final_counts = {
            str(order): store.state_count(order)
            for order in range(args.seed_order, args.target_order + 1)
        }

    state = {
        "schema_version": 1,
        "status": final_status,
        "config": config,
        "catalog_records_revalidated": len(sources),
        "sampled_seed_records": len(seeds),
        "seed_registration": seed_counts,
        "run_iterations_this_invocation": len(run_records),
        "frontier_counts": final_counts,
        "database": db_path.name,
        "database_sha256": sha256_bytes(db_path.read_bytes()),
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "scope": (
            "Discovery campaign over sampled induced subgraphs of the supplied "
            "328 McKay order-42 cores. Beam selection is heuristic and incomplete. "
            "No absence-of-witness result proves R(5,5)=43. A K43 witness is "
            "reported only after independent exact K5 validation."
        ),
    }
    state_bytes = write_json(output / "campaign-state.json", state)
    sums = {
        path.name: sha256_bytes(path.read_bytes())
        for path in sorted(output.iterdir())
        if path.is_file() and path.name != "SHA256SUMS.txt"
    }
    sums["campaign-state.json"] = sha256_bytes(state_bytes)
    (output / "SHA256SUMS.txt").write_text(
        "".join(f"{digest}  {name}\n" for name, digest in sorted(sums.items())),
        encoding="utf-8",
    )
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()
