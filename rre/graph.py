"""Validated undirected simple graphs represented by integer bitsets."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Graph:
    """An undirected simple graph; bit i in adjacency[v] denotes edge (v, i)."""

    adjacency: tuple[int, ...]

    def __post_init__(self) -> None:
        n = len(self.adjacency)
        limit = (1 << n) - 1
        for v, row in enumerate(self.adjacency):
            if not isinstance(row, int) or row < 0 or row & ~limit:
                raise ValueError(f"invalid adjacency bitset at vertex {v}")
            if row & (1 << v):
                raise ValueError(f"self-loop at vertex {v}")
            for u in range(n):
                if bool(row & (1 << u)) != bool(self.adjacency[u] & (1 << v)):
                    raise ValueError(f"asymmetric adjacency between {v} and {u}")

    @property
    def n(self) -> int:
        return len(self.adjacency)

    @property
    def edge_count(self) -> int:
        return sum(row.bit_count() for row in self.adjacency) // 2

    @classmethod
    def from_edges(cls, n: int, edges: Iterable[tuple[int, int]]) -> "Graph":
        if n < 0:
            raise ValueError("vertex count must be non-negative")
        rows = [0] * n
        for u, v in edges:
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"edge endpoint outside graph: {(u, v)}")
            if u == v:
                raise ValueError("self-loops are not allowed")
            rows[u] |= 1 << v
            rows[v] |= 1 << u
        return cls(tuple(rows))

    @classmethod
    def from_adjacency_matrix(cls, matrix: list[list[int]]) -> "Graph":
        n = len(matrix)
        if any(len(row) != n for row in matrix):
            raise ValueError("adjacency matrix must be square")
        if any(value not in (0, 1) for row in matrix for value in row):
            raise ValueError("adjacency matrix entries must be 0 or 1")
        return cls.from_edges(n, ((i, j) for i in range(n) for j in range(i + 1, n)
                                  if matrix[i][j] == 1 and matrix[j][i] == 1)) if all(
            matrix[i][j] == matrix[j][i] for i in range(n) for j in range(n)
        ) and all(matrix[i][i] == 0 for i in range(n)) else _raise_matrix()

    def edges(self) -> list[list[int]]:
        return [[u, v] for u in range(self.n) for v in range(u + 1, self.n)
                if self.adjacency[u] & (1 << v)]

    def digest(self) -> str:
        payload = json.dumps({"n": self.n, "edges": self.edges()},
                             separators=(",", ":"), sort_keys=True).encode()
        return hashlib.sha256(payload).hexdigest()


def _raise_matrix() -> Graph:
    raise ValueError("adjacency matrix must be symmetric with a zero diagonal")
