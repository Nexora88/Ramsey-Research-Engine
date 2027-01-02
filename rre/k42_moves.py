"""Degree-preserving Kempe-cycle and bounded multi-edge moves for K42 search."""
from __future__ import annotations

import hashlib
import json
import random
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .canonical import deduplicate_graphs
from .catalog_audit import encode_graph6
from .graph import Graph
from .verify import verify_graph


def _normalise_cycle(graph: Graph, cycle: Sequence[int]) -> tuple[int, ...]:
    vertices = tuple(cycle)
    if len(vertices) < 4 or len(vertices) % 2:
        raise ValueError("an alternating Kempe cycle must have even length >= 4")
    if len(set(vertices)) != len(vertices):
        raise ValueError("Kempe cycle vertices must be distinct")
    if any(type(v) is not int or not 0 <= v < graph.n for v in vertices):
        raise ValueError("Kempe cycle contains an invalid vertex")
    return vertices


def apply_kempe_cycle_switch(graph: Graph, cycle: Sequence[int]) -> Graph:
    """Exchange colours along an alternating even cycle in the edge-coloured K_n.

    Each cycle vertex is incident with one red and one blue cycle edge, so the
    move preserves every vertex's red and blue degrees. It does not guarantee
    K5-freeness; callers must run the exact verifier before accepting a result.
    """
    vertices = _normalise_cycle(graph, cycle)
    cycle_edges = tuple(
        (min(vertices[i], vertices[(i + 1) % len(vertices)]),
         max(vertices[i], vertices[(i + 1) % len(vertices)]))
        for i in range(len(vertices))
    )
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    colours = [edge in red for edge in cycle_edges]
    if any(colours[i] == colours[(i + 1) % len(colours)]
           for i in range(len(colours))):
        raise ValueError("cycle edges must alternate red and blue")
    toggled = red.symmetric_difference(cycle_edges)
    return Graph.from_edges(graph.n, sorted(toggled))


def apply_four_cycle_switch(
    graph: Graph, a: int, b: int, c: int, d: int,
) -> Graph:
    """Apply the alternating 4-cycle switch a-b-c-d-a.

    This is the degree-preserving 2-switch on an alternating four-cycle.
    """
    return apply_kempe_cycle_switch(graph, (a, b, c, d))


def apply_multi_edge_perturbation(
    graph: Graph, edges: Sequence[tuple[int, int]],
) -> Graph:
    """Toggle a deterministic batch of distinct edges (not degree preserving)."""
    if not edges:
        raise ValueError("multi-edge perturbation requires at least one edge")
    normalised: list[tuple[int, int]] = []
    for raw in edges:
        if not isinstance(raw, (tuple, list)) or len(raw) != 2:
            raise ValueError("each edge must contain two endpoints")
        u, v = raw
        if type(u) is not int or type(v) is not int:
            raise ValueError("edge endpoints must be integers")
        if not (0 <= u < graph.n and 0 <= v < graph.n) or u == v:
            raise ValueError("edge endpoints must be distinct valid vertices")
        normalised.append((min(u, v), max(u, v)))
    if len(set(normalised)) != len(normalised):
        raise ValueError("multi-edge perturbation cannot repeat an edge")
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    return Graph.from_edges(graph.n, sorted(red.symmetric_difference(normalised)))


def sample_alternating_cycle(
    graph: Graph,
    length: int,
    rng: random.Random,
    *,
    attempts: int = 128,
) -> tuple[int, ...] | None:
    """Sample a genuinely alternating even cycle instead of wasting random cycles.

    The sampler grows a simple path by choosing each next edge in the colour
    opposite to the previous edge, then checks the closing edge. A bounded
    failure means only that this sampler did not find a cycle in its attempt
    budget; it is not a statement that the graph has no alternating cycle.
    """
    if type(length) is not int or length < 4 or length > graph.n or length % 2:
        raise ValueError("length must be even and in [4, graph.n]")
    if type(attempts) is not int or attempts < 1:
        raise ValueError("attempts must be a positive integer")

    def is_red(u: int, v: int) -> bool:
        return bool(graph.adjacency[u] & (1 << v))

    for _ in range(attempts):
        first, second = rng.sample(range(graph.n), 2)
        cycle = [first, second]
        previous_colour = is_red(first, second)
        while len(cycle) < length:
            current = cycle[-1]
            candidates = [
                vertex for vertex in range(graph.n)
                if vertex not in cycle and is_red(current, vertex) != previous_colour
            ]
            if not candidates:
                break
            following = rng.choice(candidates)
            previous_colour = is_red(current, following)
            cycle.append(following)
        if len(cycle) == length and is_red(cycle[-1], cycle[0]) != previous_colour:
            return tuple(cycle)
    return None


def run_k42_kempe_discovery(
    source_graphs: tuple[Graph, ...],
    output_dir: str | Path,
    *,
    trials: int = 1_000,
    seed: int = 20261226,
    cycle_lengths: tuple[int, ...] = (4, 6, 8),
    labelg: str = "labelg",
    allow_colour_swap: bool = True,
) -> dict[str, Any]:
    """Run a bounded source-seeded Kempe-cycle search and archive novel classes.

    Source graphs must already be independently verified K42 witnesses.
    Candidate acceptance requires the exact RRE verifier and canonical
    deduplication against every supplied source graph. The supplied source set
    is only the comparison corpus; it is not asserted to be complete.
    """
    if not source_graphs or any(graph.n != 42 for graph in source_graphs):
        raise ValueError("source_graphs must be a non-empty tuple of K42 graphs")
    if type(trials) is not int or trials < 0:
        raise ValueError("trials must be a non-negative integer")
    if type(allow_colour_swap) is not bool:
        raise TypeError("allow_colour_swap must be a bool")
    if not cycle_lengths or any(
        type(length) is not int or length < 4 or length > 42 or length % 2
        for length in cycle_lengths
    ):
        raise ValueError("cycle_lengths must contain even integers in [4, 42]")
    for graph in source_graphs:
        if not verify_graph(graph)["valid"]:
            raise ValueError("source graph is not an independently verified K5-free colouring")

    rng = random.Random(seed)
    valid_candidates: list[Graph] = []
    valid_trial_indices: list[int] = []
    records: list[dict[str, Any]] = []
    for trial in range(1, trials + 1):
        source_index = rng.randrange(len(source_graphs))
        source = source_graphs[source_index]
        length = rng.choice(cycle_lengths)
        cycle = sample_alternating_cycle(source, length, rng)
        record: dict[str, Any] = {
            "trial": trial,
            "source_index": source_index,
            "source_sha256": source.digest(),
            "cycle": list(cycle) if cycle is not None else [],
            "cycle_length": length,
            "status": "rejected-no-alternating-cycle",
        }
        if cycle is None:
            record["reason"] = "no alternating cycle found within the bounded sampler attempts"
            records.append(record)
            continue
        candidate = apply_kempe_cycle_switch(source, cycle)
        record["candidate_sha256"] = candidate.digest()
        verification = verify_graph(candidate)
        record["exact_verifier_valid"] = bool(verification["valid"])
        if not verification["valid"]:
            record["status"] = "rejected-monochromatic-k5"
            record["verification"] = verification
        else:
            record["status"] = "valid-pending-canonical-deduplication"
            valid_candidates.append(candidate)
            valid_trial_indices.append(len(records))
        records.append(record)

    accepted: list[Graph] = []
    if valid_candidates:
        combined = (*source_graphs, *valid_candidates)
        representatives, matches = deduplicate_graphs(
            combined, executable=labelg,
        colour_policy="swap" if allow_colour_swap else "fixed",
        )
        representative_set = set(representatives)
        duplicate_by_candidate = {
            match.candidate_index: {
                "representative_index": match.representative_index,
                "colour_orientation": match.colour_orientation,
                "mapping": [list(pair) for pair in match.mapping],
            }
            for match in matches
        }
        for candidate_offset, candidate in enumerate(valid_candidates):
            combined_index = len(source_graphs) + candidate_offset
            trial_record = records[valid_trial_indices[candidate_offset]]
            if combined_index in representative_set:
                accepted.append(candidate)
                trial_record["status"] = "accepted-new-canonical-class"
            else:
                trial_record["status"] = "rejected-isomorphic-to-known-or-earlier-candidate"
                trial_record["isomorphism_audit"] = duplicate_by_candidate.get(combined_index)

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    graph6_payload = "".join(
        encode_graph6(graph).decode("ascii") + "\n" for graph in accepted
    ).encode("ascii")
    (root / "new_k42_classes.graph6").write_bytes(graph6_payload)
    log_payload = "".join(
        json.dumps(record, sort_keys=True) + "\n" for record in records
    ).encode("utf-8")
    (root / "kempe_trials.jsonl").write_bytes(log_payload)
    summary = {
        "schema": "rre.k42-kempe-discovery/v1",
        "seed": seed,
        "trials": trials,
        "cycle_lengths": list(cycle_lengths),
        "colour_complement_quotiented": allow_colour_swap,
        "source_graph_count": len(source_graphs),
        "valid_candidate_count": len(valid_candidates),
        "new_canonical_classes": len(accepted),
        "candidate_file": "new_k42_classes.graph6",
        "candidate_file_sha256": hashlib.sha256(graph6_payload).hexdigest(),
        "trial_log": "kempe_trials.jsonl",
        "trial_log_sha256": hashlib.sha256(log_payload).hexdigest(),
        "scope": (
            "Bounded alternating-cycle search against the supplied source corpus only; "
            "zero yield does not imply McKay catalogue completeness or K43 impossibility."
        ),
    }
    (root / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def enumerate_alternating_cycles(
    graph: Graph,
    length: int,
) -> tuple[tuple[tuple[int, ...], ...], dict[str, Any]]:
    """Exhaustively enumerate unique simple alternating cycles of one even length.

    Candidate extensions are generated from colour-specific adjacency bitsets,
    rather than scanning every vertex at every DFS node. This preserves the
    exact exhaustive search while avoiding repeated O(n) Python-level scans.
    """
    if type(length) is not int or length < 4 or length > graph.n or length % 2:
        raise ValueError("length must be even and in [4, graph.n]")

    cycles: list[tuple[int, ...]] = []
    visited_branches = 0
    completed_simple_cycles = 0
    pruned_nonminimal = 0
    all_vertices = (1 << graph.n) - 1
    red_masks = tuple(graph.adjacency)
    blue_masks = tuple(all_vertices ^ mask for mask in red_masks)

    for start in range(graph.n):
        path = [start]
        used = 1 << start
        greater_than_start = all_vertices ^ ((1 << (start + 1)) - 1)

        def dfs(
            previous_colour: bool,
            used_mask: int,
            *,
            start_vertex: int = start,
            path_vertices: list[int] = path,
            allowed_vertices: int = greater_than_start,
        ) -> None:
            nonlocal visited_branches, completed_simple_cycles, pruned_nonminimal
            current = path_vertices[-1]
            if len(path_vertices) == length:
                completed_simple_cycles += 1
                if path_vertices[1] >= path_vertices[-1]:
                    pruned_nonminimal += 1
                    return
                closing_colour = bool(red_masks[current] & (1 << start_vertex))
                if closing_colour == previous_colour:
                    return
                first_colour = bool(
                    red_masks[start_vertex] & (1 << path_vertices[1])
                )
                if first_colour != previous_colour:
                    return
                cycles.append(tuple(path_vertices))
                return

            # The next edge must have the opposite colour to the previous edge.
            colour_mask = blue_masks[current] if previous_colour else red_masks[current]
            candidates = colour_mask & allowed_vertices & ~used_mask
            while candidates:
                bit = candidates & -candidates
                candidates ^= bit
                nxt = bit.bit_length() - 1
                visited_branches += 1
                path_vertices.append(nxt)
                dfs(
                    not previous_colour,
                    used_mask | bit,
                    start_vertex=start_vertex,
                    path_vertices=path_vertices,
                    allowed_vertices=allowed_vertices,
                )
                path_vertices.pop()

        # The first edge is unrestricted; each later edge alternates by bitset.
        candidates = greater_than_start
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            second = bit.bit_length() - 1
            visited_branches += 1
            path.append(second)
            first_colour = bool(red_masks[start] & bit)
            dfs(first_colour, used | bit)
            path.pop()

    report = {
        "schema": "rre.alternating-cycle-enumeration/v1",
        "graph_order": graph.n,
        "cycle_length": length,
        "visited_dfs_branches": visited_branches,
        "completed_simple_paths_with_closure": completed_simple_cycles,
        "noncanonical_orientation_pruned": pruned_nonminimal,
        "alternating_cycles": len(cycles),
        "exhaustive": True,
        "deduplication": "minimum vertex fixed as start; second vertex < last vertex",
        "pruning": [
            "vertices below the fixed minimum start are excluded",
            "repeated vertices are excluded by a bitset",
            "opposite-colour adjacency bitsets generate only legal next vertices",
            "reverse orientation is excluded at closure",
        ],
    }
    return tuple(cycles), report
