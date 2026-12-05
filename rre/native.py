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


def count_monochromatic_k5_native(
    vertices: int, red_edges: list[tuple[int, int]],
) -> int:
    """Count red and blue K5 subgraphs exactly using the C++20 backend."""
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    if type(vertices) is not int or not 0 <= vertices <= 64:
        raise ValueError("native local search supports 0..64 vertices")
    return int(_native.count_monochromatic_k5(vertices, red_edges))


def edge_flip_delta_k5_native(
    vertices: int, red_edges: list[tuple[int, int]], u: int, v: int,
) -> int:
    """Return the exact change in total monochromatic K5 count after flipping uv."""
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    if type(vertices) is not int or not 0 <= vertices <= 64:
        raise ValueError("native local search supports 0..64 vertices")
    return int(_native.edge_flip_delta_k5(vertices, red_edges, u, v))


def simulated_annealing_k5_native(
    vertices: int, red_edges: list[tuple[int, int]], *,
    iterations: int = 100_000, seed: int = 0,
    initial_temperature: float = 2.0, cooling_rate: float = 0.99995,
) -> dict[str, object]:
    """Run bounded simulated annealing; no-witness results are inconclusive."""
    if _native is None:
        raise RuntimeError("RRE C++ extension is not installed")
    if type(vertices) is not int or not 0 <= vertices <= 64:
        raise ValueError("native local search supports 0..64 vertices")
    if type(iterations) is not int or iterations < 0:
        raise ValueError("iterations must be a non-negative integer")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if initial_temperature <= 0:
        raise ValueError("initial_temperature must be positive")
    if not 0 < cooling_rate <= 1:
        raise ValueError("cooling_rate must be in (0, 1]")
    result = dict(_native.simulated_annealing_k5(
        vertices, red_edges, iterations, seed, initial_temperature, cooling_rate,
    ))
    if result["best_energy"] == 0:
        from .graph import Graph
        from .verify import verify_graph

        verification = verify_graph(Graph.from_edges(vertices, result["best_red_edges"]))
        result["verification"] = verification
        result["witness_verified"] = bool(verification["valid"])
        if not verification["valid"]:
            raise RuntimeError("zero-energy local-search candidate failed independent RRE verification")
    else:
        result["verification"] = None
        result["witness_verified"] = None
    return result
