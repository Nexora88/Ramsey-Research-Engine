"""Strict decoder for the graph6 small-graph format (n <= 62)."""
from __future__ import annotations

from .graph import Graph

_HEADER = b">>graph6<<"


def decode_graph6(data: bytes | str) -> Graph:
    """Decode exactly one graph6 record into an undirected simple Graph.

    Supports the graph6 one-byte order header (0 <= n <= 62), optional
    standard file header, and one optional terminal newline. Multi-record
    inputs and graph6's extended order encodings are intentionally rejected.
    """
    raw = data.encode("ascii") if isinstance(data, str) else data
    raw = raw.removesuffix(b"\n").removesuffix(b"\r")
    if raw.startswith(_HEADER):
        raw = raw[len(_HEADER):]
    if not raw:
        raise ValueError("empty graph6 record")
    if any(byte < 63 or byte > 126 for byte in raw):
        raise ValueError("graph6 bytes must be in the range ASCII 63..126")
    if raw[0] == 126:
        raise ValueError("extended graph6 order headers are not supported")
    n = raw[0] - 63
    if n > 62:
        raise ValueError("graph6 order must be at most 62")
    needed = n * (n - 1) // 2
    payload = [byte - 63 for byte in raw[1:]]
    bits = [(value >> shift) & 1 for value in payload
            for shift in (5, 4, 3, 2, 1, 0)]
    if len(bits) < needed:
        raise ValueError(
            f"truncated graph6 payload: need {needed} bits, got {len(bits)}"
        )
    if len(bits) >= needed + 6:
        raise ValueError("graph6 record contains excess payload characters")
    if any(bits[needed:]):
        raise ValueError("non-zero graph6 padding bits")
    edges: list[tuple[int, int]] = []
    offset = 0
    # graph6 orders the upper triangle by columns: (0,1), then (0,2),(1,2), ...
    for j in range(1, n):
        for i in range(j):
            if bits[offset]:
                edges.append((i, j))
            offset += 1
    return Graph.from_edges(n, edges)
