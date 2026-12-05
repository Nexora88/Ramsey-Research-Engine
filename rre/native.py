"""Adapter for the optional C++ extension."""
from __future__ import annotations

try:
    from . import _native
except ImportError:
    _native = None


def native_available() -> bool:
    return _native is not None


def find_k5(adjacency: list[int]) -> list[int] | None:
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    result = _native.find_k5(adjacency)
    return list(result) if result is not None else None


def find_monochromatic_k5(adjacency: list[int]) -> dict[str, list[int]] | None:
    """Find a red K5 or blue K5 using the native backend."""
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    result = _native.find_monochromatic_k5(adjacency)
    if result is None:
        return None
    color, vertices = result
    return {"color": str(color), "vertices": list(vertices)}


def search_r55_candidate_native(
    vertices: int, *, node_limit: int = 100_000, symmetry_breaking: bool = True,
) -> dict[str, object]:
    """Run the C++20 bitboard DFS backend with Python-search-compatible semantics."""
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    if type(vertices) is not int or not 0 <= vertices <= 64:
        raise ValueError("native DFS supports 0..64 vertices")
    if type(node_limit) is not int or node_limit < 1:
        raise ValueError("node_limit must be a positive integer")
    if type(symmetry_breaking) is not bool:
        raise TypeError("symmetry_breaking must be a bool")
    return dict(_native.search_r55_candidate(vertices, node_limit, symmetry_breaking))
