"""Strict decoders for graph6 small-graph records (n <= 62)."""
from __future__ import annotations

from .graph import Graph

_HEADER = b">>graph6<<"


def decode_graph6(data: bytes | str) -> Graph:
    """Decode exactly one graph6 record into an undirected simple Graph."""
    raw = data.encode("ascii") if isinstance(data, str) else data
    raw = raw.removesuffix(b"\n").removesuffix(b"\r")
    raw = raw.removeprefix(_HEADER)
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
        raise ValueError(f"truncated graph6 payload: need {needed} bits, got {len(bits)}")
    if len(bits) >= needed + 6:
        raise ValueError("graph6 record contains excess payload characters")
    if any(bits[needed:]):
        raise ValueError("non-zero graph6 padding bits")
    edges: list[tuple[int, int]] = []
    offset = 0
    for j in range(1, n):
        for i in range(j):
            if bits[offset]:
                edges.append((i, j))
            offset += 1
    return Graph.from_edges(n, edges)


def decode_graph6_catalog(data: bytes | str) -> tuple[Graph, ...]:
    """Decode a newline-delimited graph6 catalog, optionally with its file header."""
    raw = data.encode("ascii") if isinstance(data, str) else data
    if not raw:
        raise ValueError("empty graph6 catalog")
    lines = raw.splitlines()
    if lines and lines[0] == _HEADER:
        lines = lines[1:]
    if not lines or any(not line for line in lines):
        raise ValueError("graph6 catalog contains no records or blank records")
    return tuple(decode_graph6(line) for line in lines)
