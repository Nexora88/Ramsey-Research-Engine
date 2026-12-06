"""Exact graph canonicalization and isomorphism auditing via pinned nauty.

Colour interchange is an explicit policy, never silently conflated with graph
isomorphism. Hashes are indexes only; nauty certificates decide equivalence.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from importlib.metadata import version

from .graph import Graph
from .catalog_audit import complement_graph

NAUTY_BINDING_VERSION = "2.8.8.1"
CANONICALIZER = "pynauty/nauty2_8_8"


@dataclass(frozen=True, slots=True)
class CanonicalRecord:
    certificate_sha256: str
    certificate_hex: str
    graph_sha256: str
    vertex_order: tuple[int, ...]
    canonicalizer: str
    colour_swapped: bool


def _pynauty_graph(graph: Graph):
    try:
        import pynauty
    except ImportError as exc:
        raise RuntimeError(
            "Install the pinned canonicalization extra: pip install -e '.[canonical]'"
        ) from exc
    actual = version("pynauty")
    if actual != NAUTY_BINDING_VERSION:
        raise RuntimeError(
            f"pynauty version mismatch: expected {NAUTY_BINDING_VERSION}, found {actual}"
        )
    adjacency = {
        vertex: [other for other in range(graph.n)
                 if graph.adjacency[vertex] & (1 << other)]
        for vertex in range(graph.n)
    }
    return pynauty, pynauty.Graph(
        number_of_vertices=graph.n, directed=False, adjacency_dict=adjacency
    )


def _mapping_preserves_graph(source: Graph, target: Graph,
                             mapping: tuple[int, ...]) -> bool:
    if source.n != target.n or len(mapping) != source.n:
        return False
    if sorted(mapping) != list(range(source.n)):
        return False
    for u in range(source.n):
        for v in range(u + 1, source.n):
            left = bool(source.adjacency[u] & (1 << v))
            right = bool(target.adjacency[mapping[u]] & (1 << mapping[v]))
            if left != right:
                return False
    return True


def verify_isomorphism_mapping(source: Graph, target: Graph,
                               mapping: tuple[int, ...] | list[int]) -> bool:
    """Independently check every edge and non-edge under a vertex bijection."""
    return _mapping_preserves_graph(source, target, tuple(mapping))


def canonical_record(graph: Graph, *, allow_colour_swap: bool = False) -> CanonicalRecord:
    """Return a nauty certificate and a mapping independently checked by RRE."""
    if type(allow_colour_swap) is not bool:
        raise TypeError("allow_colour_swap must be bool")
    pynauty, native = _pynauty_graph(graph)
    variants = [(False, graph)]
    if allow_colour_swap:
        variants.append((True, complement_graph(graph)))
    candidates = []
    for swapped, variant in variants:
        _, native_variant = _pynauty_graph(variant)
        certificate = pynauty.certificate(native_variant)
        order = tuple(int(v) for v in pynauty.canon_label(native_variant))
        if sorted(order) != list(range(graph.n)):
            raise RuntimeError("nauty returned a non-permutation canonical labeling")
        # pynauty's canon_label is the canonical-position -> original-vertex order.
        # Construct the canonical-position mapping and verify it exactly.
        old_to_canonical = [0] * graph.n
        for canonical_position, old_vertex in enumerate(order):
            old_to_canonical[old_vertex] = canonical_position
        canonical_edges = [
            (old_to_canonical[u], old_to_canonical[v])
            for u in range(graph.n) for v in range(u + 1, graph.n)
            if variant.adjacency[u] & (1 << v)
        ]
        canonical_graph = Graph.from_edges(graph.n, canonical_edges)
        if not _mapping_preserves_graph(variant, canonical_graph,
                                        tuple(old_to_canonical)):
            # Some pynauty releases expose the inverse convention. Check it,
            # but never accept a map without the full edge/non-edge audit.
            inverse = [0] * graph.n
            for canonical_position, old_vertex in enumerate(order):
                inverse[canonical_position] = old_vertex
            if not _mapping_preserves_graph(variant, canonical_graph, tuple(inverse)):
                raise RuntimeError("nauty labeling failed independent mapping verification")
            old_to_canonical = inverse
        candidates.append((certificate, swapped, tuple(old_to_canonical), variant))
    certificate, swapped, mapping, selected = min(candidates, key=lambda item: item[0])
    digest = hashlib.sha256(certificate).hexdigest()
    return CanonicalRecord(
        certificate_sha256=digest,
        certificate_hex=certificate.hex(),
        graph_sha256=graph.digest(),
        vertex_order=mapping,
        canonicalizer=f"{CANONICALIZER};pynauty={version('pynauty')}",
        colour_swapped=swapped,
    )


def same_isomorphism_class(left: Graph, right: Graph, *,
                           allow_colour_swap: bool = False) -> bool:
    """Exact nauty certificate equality; SHA-256 is deliberately not decisive."""
    if left.n != right.n:
        return False
    left_record = canonical_record(left, allow_colour_swap=allow_colour_swap)
    right_record = canonical_record(right, allow_colour_swap=allow_colour_swap)
    return left_record.certificate_hex == right_record.certificate_hex


def verify_mapping_between(left: Graph, right: Graph, *,
                           allow_colour_swap: bool = False) -> tuple[int, ...] | None:
    """Return a verified left->right bijection, or None if non-isomorphic."""
    if left.n != right.n:
        return None
    _, left_native = _pynauty_graph(left)
    _, right_native = _pynauty_graph(right)
    import pynauty
    left_order = tuple(int(v) for v in pynauty.canon_label(left_native))
    for swapped, target in ((False, right), (True, complement_graph(right))):
        if swapped and not allow_colour_swap:
            continue
        _, target_native = _pynauty_graph(target)
        if pynauty.certificate(left_native) != pynauty.certificate(target_native):
            continue
        right_order = tuple(int(v) for v in pynauty.canon_label(target_native))
        mapping = [0] * left.n
        for canonical_position, left_vertex in enumerate(left_order):
            mapping[left_vertex] = right_order[canonical_position]
        if _mapping_preserves_graph(left, target, tuple(mapping)):
            return tuple(mapping)
        raise RuntimeError("equal nauty certificates but returned mapping failed edge audit")
    return None
