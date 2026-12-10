"""Strict graph6 codecs; the original decoder remains limited to n <= 62."""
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


def decode_graph6_extended(data: bytes | str) -> Graph:
    """Decode one graph6 record, including the standard extended order header."""
    raw = data.encode("ascii") if isinstance(data, str) else data
    raw = raw.removesuffix(b"\\n").removesuffix(b"\\r")
    raw = raw.removeprefix(_HEADER)
    if not raw:
        raise ValueError("empty graph6 record")
    if raw[0] != 126:
        return decode_graph6(raw)
    if len(raw) >= 2 and raw[1] == 126:
        header_length = 8
        if len(raw) < header_length:
            raise ValueError("truncated extended graph6 36-bit order header")
        values = [byte - 63 for byte in raw[2:8]]
        if any(value < 0 or value > 63 for value in values):
            raise ValueError("invalid extended graph6 order header")
        n = 0
        for value in values:
            n = (n << 6) | value
    else:
        header_length = 4
        if len(raw) < header_length:
            raise ValueError("truncated extended graph6 18-bit order header")
        values = [byte - 63 for byte in raw[1:4]]
        if any(value < 0 or value > 63 for value in values):
            raise ValueError("invalid extended graph6 order header")
        n = (values[0] << 12) | (values[1] << 6) | values[2]
    needed = n * (n - 1) // 2
    payload = [byte - 63 for byte in raw[header_length:]]
    if any(value < 0 or value > 63 for value in payload):
        raise ValueError("graph6 payload bytes must be in the range ASCII 63..126")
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


def encode_graph6_extended(graph: Graph) -> bytes:
    """Encode graph6 with standard 6-, 18-, or 36-bit order headers."""
    n = graph.n
    if n <= 62:
        header = bytes([n + 63])
    elif n <= 258_047:
        header = bytes([
            126,
            ((n >> 12) & 63) + 63,
            ((n >> 6) & 63) + 63,
            (n & 63) + 63,
        ])
    elif n <= (1 << 36) - 1:
        header_values = [(n >> shift) & 63 for shift in (30, 24, 18, 12, 6, 0)]
        header = bytes([126, 126, *(value + 63 for value in header_values)])
    else:
        raise ValueError("graph6 extended encoder supports at most 2^36-1 vertices")

    bits = [
        1 if graph.adjacency[u] & (1 << v) else 0
        for v in range(1, n) for u in range(v)
    ]
    while len(bits) % 6:
        bits.append(0)
    payload = bytearray(header)
    for offset in range(0, len(bits), 6):
        value = 0
        for bit in bits[offset:offset + 6]:
            value = (value << 1) | bit
        payload.append(value + 63)
    return bytes(payload)
