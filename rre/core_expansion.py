"""Deterministic, budgeted one-vertex expansion of K5-free two-colourings.

A Graph stores red edges; absent edges are blue. Each mask assigns the new
vertex's red incidences to the existing labelled vertices. The complement
incidences are blue. Every accepted child is checked by the independent exact
monochromatic-K5 verifier.
"""
from __future__ import annotations

from dataclasses import dataclass

from .graph import Graph
from .verify import find_monochromatic_k5


@dataclass(frozen=True, slots=True)
class ExpansionBatch:
    """One deterministic interval of the one-vertex extension mask space."""

    source_order: int
    target_order: int
    source_graph_sha256: str
    red_degree_bounds: tuple[int, int] | None
    masks_total: int
    start_mask: int
    next_mask: int
    masks_examined: int
    rejected_degree: int
    rejected_k5: int
    accepted_graphs: tuple[Graph, ...]

    @property
    def complete(self) -> bool:
        """Whether this single batch covers the entire mask space from zero."""
        return self.start_mask == 0 and self.next_mask == self.masks_total

    @property
    def reaches_end(self) -> bool:
        """Whether this interval reaches the end, possibly after a prior batch."""
        return self.next_mask == self.masks_total

    @property
    def status(self) -> str:
        if self.complete:
            return "exhaustive"
        if self.reaches_end:
            return "continuation_reaches_end"
        return "budget_exhausted"

    def manifest(self) -> dict[str, object]:
        """Return a JSON-serializable, scope-explicit experiment record."""
        return {
            "schema_version": 1,
            "operation": "one_vertex_extension",
            "source_order": self.source_order,
            "target_order": self.target_order,
            "source_graph_sha256": self.source_graph_sha256,
            "red_degree_bounds": self.red_degree_bounds,
            "masks_total": self.masks_total,
            "start_mask": self.start_mask,
            "next_mask": self.next_mask,
            "masks_examined": self.masks_examined,
            "rejected_degree": self.rejected_degree,
            "rejected_k5": self.rejected_k5,
            "accepted_count": len(self.accepted_graphs),
            "accepted_graph_sha256": [
                graph.digest() for graph in self.accepted_graphs
            ],
            "status": self.status,
            "complete_for_fixed_labelled_source": self.complete,
            "reaches_end_of_mask_space": self.reaches_end,
            "interpretation": (
                "Exhaustive means every red-incidence mask for this one "
                "labelled source graph was examined. It does not establish "
                "completeness over other source graphs or all K43 colourings. "
                "Degree filtering uses only necessary final-degree feasibility."
            ),
        }


def expand_one_vertex(
    core: Graph,
    *,
    target_order: int,
    red_degree_bounds: tuple[int, int] | None = None,
    start_mask: int = 0,
    max_masks: int | None = 100_000,
) -> ExpansionBatch:
    """Enumerate a deterministic batch of one-vertex extensions of core.

    Bit i of a mask means that the new vertex is joined by a red edge to
    existing vertex i; a zero bit means blue. target_order is the final order
    used only for optional degree-feasibility pruning. start_mask and next_mask
    form a resumable, gap-free interval protocol.

    A bounded batch is explicitly non-exhaustive unless it reaches 2**core.n.
    The default cap avoids accidentally attempting an enormous full mask
    space. Set max_masks=None only when full enumeration is intended.
    """
    if type(target_order) is not int or target_order < core.n + 1:
        raise ValueError("target_order must be at least core.n + 1")
    if type(start_mask) is not int or not 0 <= start_mask < (1 << core.n):
        raise ValueError("start_mask must identify an unexamined extension mask")
    if max_masks is not None and (type(max_masks) is not int or max_masks < 1):
        raise ValueError("max_masks must be a positive integer or None")

    if red_degree_bounds is not None:
        if (
            not isinstance(red_degree_bounds, tuple)
            or len(red_degree_bounds) != 2
            or any(type(value) is not int for value in red_degree_bounds)
        ):
            raise ValueError("red_degree_bounds must be a pair of integers")
        lower, upper = red_degree_bounds
        if not 0 <= lower <= upper < target_order:
            raise ValueError("red degree bounds must satisfy 0 <= lower <= upper < target_order")

    if find_monochromatic_k5(core) is not None:
        raise ValueError("the source core already contains a monochromatic K5")

    masks_total = 1 << core.n
    stop_mask = masks_total if max_masks is None else min(
        masks_total, start_mask + max_masks
    )
    remaining_after_extension = target_order - (core.n + 1)
    core_edges = [
        (u, v)
        for u in range(core.n)
        for v in range(u + 1, core.n)
        if core.adjacency[u] & (1 << v)
    ]
    accepted: list[Graph] = []
    rejected_degree = 0
    rejected_k5 = 0

    for mask in range(start_mask, stop_mask):
        if red_degree_bounds is not None:
            lower, upper = red_degree_bounds
            feasible = all(
                degree <= upper and degree + remaining_after_extension >= lower
                for vertex, row in enumerate(core.adjacency)
                for degree in (
                    row.bit_count() + int(bool(mask & (1 << vertex))),
                )
            )
            new_degree = mask.bit_count()
            feasible = feasible and (
                new_degree <= upper
                and new_degree + remaining_after_extension >= lower
            )
            if not feasible:
                rejected_degree += 1
                continue

        new_vertex = core.n
        red_edges = core_edges + [
            (vertex, new_vertex)
            for vertex in range(core.n)
            if mask & (1 << vertex)
        ]
        candidate = Graph.from_edges(core.n + 1, red_edges)
        if find_monochromatic_k5(candidate) is not None:
            rejected_k5 += 1
            continue
        accepted.append(candidate)

    return ExpansionBatch(
        source_order=core.n,
        target_order=target_order,
        source_graph_sha256=core.digest(),
        red_degree_bounds=red_degree_bounds,
        masks_total=masks_total,
        start_mask=start_mask,
        next_mask=stop_mask,
        masks_examined=stop_mask - start_mask,
        rejected_degree=rejected_degree,
        rejected_k5=rejected_k5,
        accepted_graphs=tuple(accepted),
    )
