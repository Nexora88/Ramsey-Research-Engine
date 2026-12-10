"""SAT-based exact one-vertex extensions of a fixed K5-free two-colouring."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from itertools import combinations
from typing import Any

from .graph import Graph
from .verify import find_monochromatic_k5


@dataclass(frozen=True, slots=True)
class ExtensionCNF:
    source_order: int
    source_graph_sha256: str
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]

    @property
    def variable_count(self) -> int:
        return len(self.variables)

    @property
    def clause_count(self) -> int:
        return len(self.clauses)

    def dimacs(self) -> bytes:
        lines = [
            "c RRE one-vertex extension; true=red; false=blue",
            f"c source_order {self.source_order}",
            f"c source_graph_sha256 {self.source_graph_sha256}",
        ]
        lines.extend(
            f"c var {i} edge {u} {v}"
            for i, (u, v) in enumerate(self.variables, 1)
        )
        lines.append(f"p cnf {self.variable_count} {self.clause_count}")
        lines.extend(" ".join(map(str, clause)) + " 0" for clause in self.clauses)
        return ("\n".join(lines) + "\n").encode("ascii")

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.dimacs()).hexdigest()


def build_extension_cnf(core: Graph) -> ExtensionCNF:
    """Encode all K5 constraints involving exactly one new vertex."""
    violation = find_monochromatic_k5(core)
    if violation is not None:
        raise ValueError("source core already contains a monochromatic K5")
    variables = tuple((v, core.n) for v in range(core.n))
    clauses: list[tuple[int, ...]] = []
    for four in combinations(range(core.n), 4):
        red = all(bool(core.adjacency[u] & (1 << v))
                  for u, v in combinations(four, 2))
        blue = all(not bool(core.adjacency[u] & (1 << v))
                   for u, v in combinations(four, 2))
        if red:
            clauses.append(tuple(-(v + 1) for v in four))
        elif blue:
            clauses.append(tuple(v + 1 for v in four))
    return ExtensionCNF(core.n, core.digest(), variables, tuple(clauses))


def reconstruct_extension(core: Graph, formula: ExtensionCNF,
                           assignment: dict[int, bool]) -> Graph:
    """Reconstruct and independently validate a complete SAT extension model."""
    if formula.source_order != core.n or formula.source_graph_sha256 != core.digest():
        raise ValueError("formula does not belong to this exact source core")
    expected = set(range(1, core.n + 1))
    if set(assignment) != expected or any(type(v) is not bool for v in assignment.values()):
        raise ValueError("assignment must define every extension variable as bool")
    red_edges = [tuple(edge) for edge in core.edges()]
    red_edges.extend((v, core.n) for v in range(core.n) if assignment[v + 1])
    child = Graph.from_edges(core.n + 1, red_edges)
    if find_monochromatic_k5(child) is not None:
        raise ValueError("SAT model failed independent full-graph K5 validation")
    return child


def solve_extension(core: Graph, *, solver_name: str = "glucose4",
                    conflict_budget: int | None = None) -> dict[str, Any]:
    """Run python-sat; solver UNSAT is explicitly not proof-verified."""
    formula = build_extension_cnf(core)
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError("install the solvers extra to run SAT extensions") from exc
    if conflict_budget is not None and (type(conflict_budget) is not int or conflict_budget < 1):
        raise ValueError("conflict_budget must be a positive integer")
    with Solver(name=solver_name, bootstrap_with=formula.clauses) as solver:
        if conflict_budget is None:
            result = solver.solve()
        else:
            solver.conf_budget(conflict_budget)
            result = solver.solve_limited(expect_interrupt=True)
        common = {
            "source_graph_sha256": core.digest(),
            "formula_sha256": formula.sha256,
            "variables": formula.variable_count,
            "clauses": formula.clause_count,
            "solver": solver_name,
        }
        if result is True:
            model = solver.get_model()
            assignment = {abs(lit): lit > 0 for lit in model if abs(lit) <= core.n}
            child = reconstruct_extension(core, formula, assignment)
            return {**common, "status": "SAT", "graph": child,
                    "graph_sha256": child.digest(), "independent_validation": "PASS",
                    "proof_status": "not_applicable"}
        if result is False:
            return {**common, "status": "UNSAT_UNVERIFIED",
                    "proof_status": "external_DRAT_check_required"}
        return {**common, "status": "UNKNOWN", "proof_status": "none"}
