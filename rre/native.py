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
