"""Import a PR #99-style SQLite frontier into the verified candidate archive."""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any

from rre.candidate_archive import CandidateArchive
from rre.graph6 import decode_graph6_extended


def import_frontier(
    database: Path,
    archive_dir: Path,
    *,
    run_id: str | None = None,
    source_revision: str | None = None,
    order: int | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    if not database.is_file():
        raise FileNotFoundError(database)
    if order is not None and order < 1:
        raise ValueError("order must be positive")
    if limit is not None and limit < 1:
        raise ValueError("limit must be positive")

    uri = database.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.row_factory = sqlite3.Row
    try:
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(states)")}
        required = {
            "canonical_graph6", "graph_order", "layer",
            "source_graph_sha256", "representative_sha256",
        }
        missing = required - columns
        if missing:
            raise ValueError(f"frontier database is missing columns: {sorted(missing)}")

        query = (
            "SELECT canonical_graph6, graph_order, layer, "
            "source_graph_sha256, representative_sha256 FROM states"
        )
        parameters: list[Any] = []
        if order is not None:
            query += " WHERE graph_order = ?"
            parameters.append(order)
        query += " ORDER BY graph_order, canonical_graph6"
        if limit is not None:
            query += " LIMIT ?"
            parameters.append(limit)

        archive = CandidateArchive(archive_dir)
        totals = {
            "records_read": 0,
            "verified_target_order_witness": 0,
            "verified_k5_free_candidate": 0,
            "rejected_monochromatic_k5": 0,
        }
        for row in connection.execute(query, parameters):
            graph = decode_graph6_extended(row["canonical_graph6"])
            if graph.n != row["graph_order"] or graph.n != row["layer"]:
                raise ValueError(
                    "frontier layer/order mismatch for "
                    f"{row['representative_sha256']}"
                )
            record = archive.archive_candidate(
                graph,
                source="inside-out-growth-frontier",
                generator="rre.inside_out.FrontierStore",
                source_revision=source_revision,
                run_id=run_id,
                target_order=43,
                parameters={
                    "frontier_order": row["graph_order"],
                    "layer": row["layer"],
                    "source_graph_sha256": row["source_graph_sha256"],
                    "representative_sha256": row["representative_sha256"],
                    "importer": "scripts/archive_inside_out_candidates.py",
                },
            )
            totals["records_read"] += 1
            totals[record["classification"]] += 1

        totals["archive_verification"] = archive.verify_archive()
        if not totals["archive_verification"]["valid"]:
            raise RuntimeError(
                "candidate archive failed verification: "
                + json.dumps(totals["archive_verification"], sort_keys=True)
            )
        return totals
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--source-revision")
    parser.add_argument("--order", type=int, help="Import only one graph order")
    parser.add_argument("--limit", type=int, help="Import at most N rows (smoke tests)")
    args = parser.parse_args()
    report = import_frontier(
        args.database,
        args.output_dir,
        run_id=args.run_id,
        source_revision=args.source_revision,
        order=args.order,
        limit=args.limit,
    )
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
