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
