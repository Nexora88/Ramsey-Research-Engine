"""Persistent, canonical, inside-out expansion of K5-free Ramsey cores."""
from __future__ import annotations

import hashlib
import json
import random
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .canonical import CanonicalRecord, canonicalize_graphs
from .core_expansion import expand_one_vertex
from .graph import Graph
from .graph6 import decode_graph6
from .verify import find_monochromatic_k5, verify_graph


@dataclass(frozen=True, slots=True)
class SeedRecord:
    graph: Graph
    source_graph_sha256: str
    selected_vertices: tuple[int, ...]
    strategy: str
    seed: int

    def manifest(self) -> dict[str, Any]:
        return {
            "source_graph_sha256": self.source_graph_sha256,
            "selected_vertices": list(self.selected_vertices),
            "strategy": self.strategy,
            "seed": self.seed,
            "graph_sha256": self.graph.digest(),
            "order": self.graph.n,
        }


def induced_subgraph(graph: Graph, vertices: Sequence[int]) -> Graph:
    """Return the induced two-colouring on a strictly increasing vertex set."""
    selected = tuple(vertices)
    if len(selected) < 1 or len(set(selected)) != len(selected):
        raise ValueError("vertices must be a non-empty sequence without duplicates")
    if any(type(vertex) is not int or not 0 <= vertex < graph.n for vertex in selected):
        raise ValueError("vertices contain an invalid source vertex")
    if tuple(sorted(selected)) != selected:
        raise ValueError("vertices must be strictly increasing")
    index = {old: new for new, old in enumerate(selected)}
    red_edges = [
        (index[u], index[v])
        for u in selected
        for v in selected
        if u < v and graph.adjacency[u] & (1 << v)
    ]
    return Graph.from_edges(len(selected), red_edges)


def sample_induced_seeds(
    source_graphs: Sequence[Graph],
    *,
    seed_order: int = 24,
    samples_per_source: int = 8,
    random_seed: int = 55_2026,
) -> list[SeedRecord]:
    """Extract deterministic K20-K24-style induced seeds from verified cores.

    Every source and extracted seed is checked for monochromatic K5. The
    sampling strategies are discovery-oriented, not a complete catalogue of
    all induced subgraphs or all possible smaller Ramsey cores.
    """
    if type(seed_order) is not int or seed_order < 5:
        raise ValueError("seed_order must be an integer >= 5")
    if type(samples_per_source) is not int or samples_per_source < 0:
        raise ValueError("samples_per_source must be a non-negative integer")
    if type(random_seed) is not int:
        raise TypeError("random_seed must be an integer")

    output: list[SeedRecord] = []
    for source_index, source in enumerate(source_graphs):
        if seed_order > source.n:
            raise ValueError("seed_order cannot exceed a source graph order")
        if find_monochromatic_k5(source) is not None:
            raise ValueError(
                f"source graph {source.digest()} is not a K5-free two-colouring"
            )

        degrees = [row.bit_count() for row in source.adjacency]
        low = tuple(sorted(range(source.n), key=lambda v: (degrees[v], v))[:seed_order])
        high = tuple(sorted(range(source.n), key=lambda v: (-degrees[v], v))[:seed_order])
        subsets: list[tuple[str, tuple[int, ...], int]] = [
            ("degree-low", tuple(sorted(low)), random_seed),
            ("degree-high", tuple(sorted(high)), random_seed),
        ]
        rng_seed = random_seed + source_index * 1_000_003
        seen_subsets = {tuple(sorted(low)), tuple(sorted(high))}
        for sample_index in range(samples_per_source):
            trial_seed = rng_seed + sample_index
            sample_rng = random.Random(trial_seed)
            selected = tuple(sorted(sample_rng.sample(range(source.n), seed_order)))
            if selected not in seen_subsets:
                seen_subsets.add(selected)
                subsets.append(("random", selected, trial_seed))

        seen_graphs: set[str] = set()
        for strategy, selected, trial_seed in subsets:
            seed_graph = induced_subgraph(source, selected)
            if find_monochromatic_k5(seed_graph) is not None:
                raise RuntimeError("an induced subgraph of a valid source failed K5 validation")
            digest = seed_graph.digest()
            if digest in seen_graphs:
                continue
            seen_graphs.add(digest)
            output.append(SeedRecord(
                graph=seed_graph,
                source_graph_sha256=source.digest(),
                selected_vertices=selected,
                strategy=strategy,
                seed=trial_seed,
            ))
    return output


class FrontierStore:
    """SQLite-backed canonical state registry with resumable mask cursors.

    Canonical graph6 strings are unique keys. Records are produced by
    rre.canonical.canonicalize_graphs, which checks nauty's canonical output
    against each input with an independent NetworkX isomorphism mapping.
    """

    def __init__(self, path: str | Path, *, colour_policy: str = "swap") -> None:
        if colour_policy not in ("fixed", "swap"):
            raise ValueError("colour_policy must be 'fixed' or 'swap'")
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.colour_policy = colour_policy
        self._db = sqlite3.connect(self.path)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=NORMAL")
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS states (
                canonical_graph6 TEXT PRIMARY KEY,
                graph_order INTEGER NOT NULL,
                layer INTEGER NOT NULL,
                canonical_sha256 TEXT NOT NULL,
                representative_sha256 TEXT NOT NULL,
                source_graph_sha256 TEXT NOT NULL,
                extension_mask TEXT,
                colour_orientation TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS states_by_layer
                ON states(layer, canonical_graph6);
            CREATE TABLE IF NOT EXISTS duplicates (
                candidate_sha256 TEXT NOT NULL,
                canonical_graph6 TEXT NOT NULL,
                source_graph_sha256 TEXT NOT NULL,
                extension_mask TEXT NOT NULL,
                layer INTEGER NOT NULL,
                PRIMARY KEY(candidate_sha256, source_graph_sha256, extension_mask, layer)
            );
            CREATE TABLE IF NOT EXISTS witnesses (
                graph_sha256 TEXT PRIMARY KEY,
                graph_order INTEGER NOT NULL,
                red_edges_json TEXT NOT NULL,
                source_graph_sha256 TEXT NOT NULL,
                extension_mask TEXT,
                verification_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS progress (
                source_graph_sha256 TEXT NOT NULL,
                target_order INTEGER NOT NULL,
                next_mask INTEGER NOT NULL,
                masks_total INTEGER NOT NULL,
                PRIMARY KEY(source_graph_sha256, target_order)
            );
            """
        )
        self._db.commit()

    def close(self) -> None:
        self._db.commit()
        self._db.close()

    def __enter__(self) -> FrontierStore:
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()

    @staticmethod
    def _extension_mask(graph: Graph) -> int | None:
        if graph.n < 2:
            return None
        return graph.adjacency[-1] & ((1 << (graph.n - 1)) - 1)

    def add_canonical_batch(
        self,
        graphs: Sequence[Graph],
        records: Sequence[CanonicalRecord],
        *,
        layer: int,
        source_graph_sha256: str | Sequence[str] | None = None,
    ) -> dict[str, int]:
        """Persist already canonicalization-verified records, suppressing repeats."""
        if len(graphs) != len(records):
            raise ValueError("graphs and canonical records must have equal lengths")
        if type(layer) is not int or layer < 5:
            raise ValueError("layer must be an integer >= 5")
        if isinstance(source_graph_sha256, str):
            sources = [source_graph_sha256] * len(graphs)
        elif source_graph_sha256 is None:
            sources = [graph.digest() for graph in graphs]
        else:
            sources = list(source_graph_sha256)
        if len(sources) != len(graphs):
            raise ValueError("source provenance count must match graph count")

        new_unique = 0
        duplicates = 0
        with self._db:
            for graph, record, source_sha in zip(graphs, records, sources, strict=True):
                if record.input_sha256 != graph.digest():
                    raise ValueError("canonical record input hash does not match graph")
                canonical_bytes = record.canonical_graph6.encode("ascii")
                canonical_sha = hashlib.sha256(canonical_bytes).hexdigest()
                if canonical_sha != record.canonical_sha256:
                    raise ValueError("canonical record SHA-256 mismatch")
                representative = decode_graph6(canonical_bytes)
                if representative.n != graph.n:
                    raise ValueError("canonical representative changed graph order")
                mask = self._extension_mask(graph)
                cursor = self._db.execute(
                    """
                    INSERT OR IGNORE INTO states (
                        canonical_graph6, graph_order, layer, canonical_sha256,
                        representative_sha256, source_graph_sha256,
                        extension_mask, colour_orientation
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record.canonical_graph6,
                        graph.n,
                        layer,
                        canonical_sha,
                        representative.digest(),
                        source_sha,
                        None if mask is None else str(mask),
                        record.colour_orientation,
                    ),
                )
                if cursor.rowcount == 1:
                    new_unique += 1
                else:
                    duplicates += 1
                    self._db.execute(
                        """
                        INSERT OR IGNORE INTO duplicates (
                            candidate_sha256, canonical_graph6,
                            source_graph_sha256, extension_mask, layer
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            graph.digest(),
                            record.canonical_graph6,
                            source_sha,
                            "" if mask is None else str(mask),
                            layer,
                        ),
                    )
        return {"new_unique": new_unique, "duplicates": duplicates}

    def canonicalize_and_add(
        self,
        graphs: Sequence[Graph],
        *,
        layer: int,
        source_graph_sha256: str,
        executable: str = "labelg",
    ) -> dict[str, int]:
        records = canonicalize_graphs(
            graphs, executable=executable, colour_policy=self.colour_policy
        )
        return self.add_canonical_batch(
            graphs, records, layer=layer, source_graph_sha256=source_graph_sha256
        )

    def add_seed_records(
        self,
        seeds: Sequence[SeedRecord],
        *,
        canonical_batch_size: int = 128,
        executable: str = "labelg",
    ) -> dict[str, int]:
        if type(canonical_batch_size) is not int or canonical_batch_size < 1:
            raise ValueError("canonical_batch_size must be a positive integer")
        totals = {"new_unique": 0, "duplicates": 0}
        for start in range(0, len(seeds), canonical_batch_size):
            batch = seeds[start:start + canonical_batch_size]
            graphs = [record.graph for record in batch]
            canonical = canonicalize_graphs(
                graphs, executable=executable, colour_policy=self.colour_policy
            )
            counts = self.add_canonical_batch(
                graphs,
                canonical,
                layer=graphs[0].n,
                source_graph_sha256=[record.source_graph_sha256 for record in batch],
            )
            totals["new_unique"] += counts["new_unique"]
            totals["duplicates"] += counts["duplicates"]
        return totals

    def get_frontier(self, order: int) -> list[Graph]:
        rows = self._db.execute(
            "SELECT canonical_graph6 FROM states WHERE layer = ? ORDER BY canonical_graph6",
            (order,),
        ).fetchall()
        return [decode_graph6(row[0].encode("ascii")) for row in rows]

    def state_count(self, order: int) -> int:
        row = self._db.execute(
            "SELECT COUNT(*) FROM states WHERE layer = ?", (order,)
        ).fetchone()
        return int(row[0])

    def next_mask(self, source_graph_sha256: str, target_order: int) -> int:
        row = self._db.execute(
            """
            SELECT next_mask FROM progress
            WHERE source_graph_sha256 = ? AND target_order = ?
            """,
            (source_graph_sha256, target_order),
        ).fetchone()
        return 0 if row is None else int(row[0])

    def record_progress(
        self,
        source_graph_sha256: str,
        target_order: int,
        start_mask: int,
        next_mask: int,
        masks_total: int,
    ) -> None:
        if type(target_order) is not int or target_order < 5:
            raise ValueError("target_order must be an integer >= 5")
        if any(type(value) is not int for value in (start_mask, next_mask, masks_total)):
            raise TypeError("mask progress values must be integers")
        if not 1 <= masks_total or not 0 <= start_mask <= next_mask <= masks_total:
            raise ValueError("mask progress interval is invalid")
        with self._db:
            row = self._db.execute(
                """
                SELECT next_mask, masks_total FROM progress
                WHERE source_graph_sha256 = ? AND target_order = ?
                """,
                (source_graph_sha256, target_order),
            ).fetchone()
            if row is None:
                if start_mask != 0:
                    raise ValueError("first progress interval must start at mask zero")
            elif int(row[0]) != start_mask or int(row[1]) != masks_total:
                raise ValueError("progress interval must continue without gaps or overlap")
            self._db.execute(
                """
                INSERT INTO progress (
                    source_graph_sha256, target_order, next_mask, masks_total
                ) VALUES (?, ?, ?, ?)
                ON CONFLICT(source_graph_sha256, target_order)
                DO UPDATE SET next_mask = excluded.next_mask
                """,
                (source_graph_sha256, target_order, next_mask, masks_total),
            )

    def record_witness(
        self,
        graph: Graph,
        source_graph_sha256: str,
        verification: dict[str, Any],
    ) -> dict[str, Any]:
        if graph.n != 43 or not verification.get("valid"):
            raise ValueError("only independently verified K43 graphs are witnesses")
        mask = self._extension_mask(graph)
        record = {
            "graph_sha256": graph.digest(),
            "red_edges": [list(edge) for edge in graph.edges()],
            "source_graph_sha256": source_graph_sha256,
            "extension_mask": mask,
            "verification": verification,
        }
        with self._db:
            self._db.execute(
                """
                INSERT OR IGNORE INTO witnesses (
                    graph_sha256, graph_order, red_edges_json,
                    source_graph_sha256, extension_mask, verification_json
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    graph.digest(),
                    graph.n,
                    json.dumps(record["red_edges"], sort_keys=True),
                    source_graph_sha256,
                    None if mask is None else str(mask),
                    json.dumps(verification, sort_keys=True),
                ),
            )
        return record

    def source_complete(self, source_graph_sha256: str, target_order: int) -> bool:
        row = self._db.execute(
            """
            SELECT next_mask, masks_total FROM progress
            WHERE source_graph_sha256 = ? AND target_order = ?
            """,
            (source_graph_sha256, target_order),
        ).fetchone()
        return row is not None and int(row[0]) == int(row[1])


def degree_balance_score(graph: Graph) -> int:
    """Heuristic only: favour partial cores with balanced current red degrees."""
    expected_twice = graph.n - 1
    return sum(
        (2 * row.bit_count() - expected_twice) ** 2
        for row in graph.adjacency
    )


def expand_frontier_layer(
    store: FrontierStore,
    source_graphs: Sequence[Graph],
    *,
    target_order: int = 43,
    red_degree_bounds: tuple[int, int] | None = (18, 24),
    max_total_masks: int | None = 100_000,
    max_masks_per_source: int = 10_000,
    canonical_batch_size: int = 128,
    executable: str = "labelg",
) -> dict[str, Any]:
    """Expand a layer in resumable, round-robin mask batches and deduplicate it."""
    if max_total_masks is not None and (
        type(max_total_masks) is not int or max_total_masks < 1
    ):
        raise ValueError("max_total_masks must be a positive integer or None")
    if type(max_masks_per_source) is not int or max_masks_per_source < 1:
        raise ValueError("max_masks_per_source must be a positive integer")
    if type(canonical_batch_size) is not int or canonical_batch_size < 1:
        raise ValueError("canonical_batch_size must be a positive integer")

    unique_sources = {graph.digest(): graph for graph in source_graphs}
    sources = [unique_sources[key] for key in sorted(unique_sources)]
    if not sources:
        return {
            "status": "empty_frontier",
            "target_order": target_order,
            "source_count": 0,
            "masks_examined": 0,
            "new_unique_states": 0,
            "duplicate_states": 0,
        }

    remaining = max_total_masks
    masks_examined = rejected_degree = rejected_k5 = accepted = 0
    new_unique = duplicates = 0
    witness_record: dict[str, Any] | None = None
    while remaining is None or remaining > 0:
        made_progress = False
        for source in sources:
            masks_total = 1 << source.n
            start_mask = store.next_mask(source.digest(), target_order)
            if start_mask >= masks_total:
                continue
            if remaining is not None and remaining <= 0:
                break
            limit = max_masks_per_source
            if remaining is not None:
                limit = min(limit, remaining)
            batch = expand_one_vertex(
                source,
                target_order=target_order,
                red_degree_bounds=red_degree_bounds,
                start_mask=start_mask,
                max_masks=limit,
            )
            if target_order == 43:
                for candidate in batch.accepted_graphs:
                    verification = verify_graph(candidate)
                    if verification["valid"]:
                        witness_record = store.record_witness(
                            candidate, source.digest(), verification
                        )
                        break
            for start in range(0, len(batch.accepted_graphs), canonical_batch_size):
                candidates = batch.accepted_graphs[start:start + canonical_batch_size]
                counts = store.canonicalize_and_add(
                    candidates,
                    layer=target_order,
                    source_graph_sha256=source.digest(),
                    executable=executable,
                )
                new_unique += counts["new_unique"]
                duplicates += counts["duplicates"]
            store.record_progress(
                source.digest(),
                target_order,
                batch.start_mask,
                batch.next_mask,
                batch.masks_total,
            )
            masks_examined += batch.masks_examined
            rejected_degree += batch.rejected_degree
            rejected_k5 += batch.rejected_k5
            accepted += len(batch.accepted_graphs)
            made_progress = True
            if remaining is not None:
                remaining -= batch.masks_examined
                if remaining <= 0:
                    break
            if witness_record is not None:
                break
        if witness_record is not None or not made_progress:
            break

    completed = sum(
        store.source_complete(source.digest(), target_order) for source in sources
    )
    incomplete = len(sources) - completed
    return {
        "status": (
            "witness_found" if witness_record is not None else (
                "layer_exhaustive_for_supplied_sources"
                if incomplete == 0 else "budget_exhausted"
            )
        ),
        "target_order": target_order,
        "max_total_masks": max_total_masks,
        "max_masks_per_source": max_masks_per_source,
        "canonical_batch_size": canonical_batch_size,
        "colour_policy": store.colour_policy,
        "source_count": len(sources),
        "completed_source_count": completed,
        "incomplete_source_count": incomplete,
        "masks_examined": masks_examined,
        "rejected_degree": rejected_degree,
        "rejected_k5": rejected_k5,
        "accepted_before_deduplication": accepted,
        "new_unique_states": new_unique,
        "duplicate_states": duplicates,
        "stored_frontier_size": store.state_count(target_order),
        "witness": witness_record,
        "scope": (
            "Exact one-vertex extensions of the supplied labelled source graphs "
            "over the recorded mask intervals. Exhaustive layer status is only "
            "relative to those supplied sources; it is not a complete K43 search."
        ),
    }


def run_inside_out_layers(
    store: FrontierStore,
    *,
    seed_order: int = 24,
    target_order: int = 43,
    red_degree_bounds: tuple[int, int] | None = (18, 24),
    max_total_masks_per_layer: int | None = 100_000,
    max_masks_per_source: int = 10_000,
    canonical_batch_size: int = 128,
    beam_width: int | None = None,
    executable: str = "labelg",
) -> dict[str, Any]:
    """Run K(seed_order)->...->K(target_order) using a persistent frontier.

    Optional beam selection is a discovery heuristic. Any beam-pruned layer is
    explicitly marked incomplete even when all selected sources were exhausted.
    """
    if type(seed_order) is not int or type(target_order) is not int:
        raise TypeError("seed_order and target_order must be integers")
    if seed_order < 5 or target_order < seed_order:
        raise ValueError("require 5 <= seed_order <= target_order")
    if beam_width is not None and (type(beam_width) is not int or beam_width < 1):
        raise ValueError("beam_width must be a positive integer or None")

    reports = []
    any_beam_pruned = False
    for source_order in range(seed_order, target_order):
        frontier = store.get_frontier(source_order)
        if not frontier:
            return {
                "status": "frontier_empty",
                "seed_order": seed_order,
                "target_order": target_order,
                "completed_layers": reports,
                "stopped_at_order": source_order,
            }
        selected = frontier
        beam_pruned = beam_width is not None and len(frontier) > beam_width
        if beam_pruned:
            selected = sorted(
                frontier,
                key=lambda graph: (degree_balance_score(graph), graph.digest()),
            )[:beam_width]
            any_beam_pruned = True
        report = expand_frontier_layer(
            store,
            selected,
            target_order=target_order,
            red_degree_bounds=red_degree_bounds,
            max_total_masks=max_total_masks_per_layer,
            max_masks_per_source=max_masks_per_source,
            canonical_batch_size=canonical_batch_size,
            executable=executable,
        )
        report["source_order"] = source_order
        report["frontier_size"] = len(frontier)
        report["selected_source_count"] = len(selected)
        report["beam_pruned"] = beam_pruned
        report["complete_for_entire_stored_frontier"] = (
            not beam_pruned
            and report["status"] == "layer_exhaustive_for_supplied_sources"
        )
        reports.append(report)
        if report["status"] == "witness_found":
            return {
                "status": "verified_k43_witness_found",
                "seed_order": seed_order,
                "target_order": target_order,
                "completed_layers": reports,
                "witness": report["witness"],
                "coverage_complete": False,
            }
        if report["status"] != "layer_exhaustive_for_supplied_sources":
            # In beam mode, a bounded partial frontier is useful for discovery:
            # advance with the unique children found so far, but keep the
            # incomplete-coverage status explicit. Without beam mode, stop so
            # the caller can resume the exact same layer without pruning.
            if beam_width is None or store.state_count(source_order + 1) == 0:
                return {
                    "status": "budget_exhausted",
                    "seed_order": seed_order,
                    "target_order": target_order,
                    "completed_layers": reports,
                    "stopped_at_order": source_order,
                    "coverage_complete": False,
                }
            any_beam_pruned = True
    return {
        "status": "heuristic_beam_search_completed" if (any_beam_pruned or beam_width is not None)
        else "layered_search_completed_for_stored_frontiers",
        "seed_order": seed_order,
        "target_order": target_order,
        "max_total_masks_per_layer": max_total_masks_per_layer,
        "max_masks_per_source": max_masks_per_source,
        "canonical_batch_size": canonical_batch_size,
        "beam_width": beam_width,
        "red_degree_bounds": red_degree_bounds,
        "completed_layers": reports,
        "coverage_complete": not any_beam_pruned,
        "scope": (
            "Coverage is limited to the supplied sampled seed set and stored "
            "frontiers. It is not a completeness certificate for all K43 graphs."
        ),
    }
