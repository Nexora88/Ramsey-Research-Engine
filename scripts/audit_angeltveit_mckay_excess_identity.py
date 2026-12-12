"""Exhaustively validate Angeltveit-McKay's excess identity on small graphs.

The paper's Equation (1) is an exact counting identity, not the full LP/gluing
proof. This script verifies the identity for every labelled simple graph up to
the requested small order, using direct induced-subgraph edge counts.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
from typing import Any


def edge_count(adjacency: tuple[int, ...], vertices_mask: int) -> int:
    total = 0
    for u, row in enumerate(adjacency):
        if vertices_mask & (1 << u):
            total += (row & vertices_mask).bit_count()
    return total // 2


def excess_numerator(adjacency: tuple[int, ...]) -> int:
    """Return twice the Equation (1) excess; it must be exactly zero."""
    n = len(adjacency)
    full = (1 << n) - 1
    total = 0
    for v, row in enumerate(adjacency):
        degree = row.bit_count()
        vertex_bit = 1 << v
        neighbourhood = row
        dual_neighbourhood = full ^ neighbourhood ^ vertex_bit
        e_plus = edge_count(adjacency, neighbourhood)
        e_minus = edge_count(adjacency, dual_neighbourhood)
        total += 2 * (e_minus - e_plus) - degree * (n - 2 * degree)
    return total


def enumerate_order(n: int) -> dict[str, Any]:
    pairs = tuple(itertools.combinations(range(n), 2))
    total_graphs = 1 << len(pairs)
    checked = 0
    failures: list[dict[str, Any]] = []
    for mask in range(total_graphs):
        rows = [0] * n
        for bit, (u, v) in enumerate(pairs):
            if mask & (1 << bit):
                rows[u] |= 1 << v
                rows[v] |= 1 << u
        value = excess_numerator(tuple(rows))
        checked += 1
        if value != 0:
            failures.append({"edge_mask": mask, "excess_numerator": value})
            if len(failures) >= 10:
                break
    return {
        "order": n,
        "labelled_graphs_expected": total_graphs,
        "labelled_graphs_checked": checked,
        "identity_holds_for_all_checked": not failures and checked == total_graphs,
        "failures": failures,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-order", type=int, default=6)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not 1 <= args.max_order <= 7:
        raise SystemExit("--max-order must be between 1 and 7 for this exhaustive audit")
    orders = [enumerate_order(n) for n in range(1, args.max_order + 1)]
    if any(not row["identity_holds_for_all_checked"] for row in orders):
        raise SystemExit("excess identity counterexample found")
    report = {
        "paper": "Angeltveit and McKay (2026), R(5,5) <= 46",
        "equation": "2*sum_v(e(F_v^-)-e(F_v^+)) - sum_v d(v)*(n-2*d(v)) = 0",
        "method": "exhaustive labelled graph enumeration and direct induced edge counts",
        "orders": orders,
        "total_labelled_graphs_checked": sum(row["labelled_graphs_checked"] for row in orders),
        "interpretation": (
            "This validates the foundational excess identity on all labelled "
            "graphs through the stated order. It does not reproduce the paper's "
            "LP feasible-region reductions, high-edge R(4,5,n) censuses, pointed "
            "graph gluing, or Theorem 1.1."
        ),
    }
    payload = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_bytes(payload)
    Path(args.output + ".sha256").write_text(
        hashlib.sha256(payload).hexdigest() + "  " + Path(args.output).name + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
