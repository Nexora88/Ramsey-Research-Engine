"""Independent Boolean SAT/SMT encodings of two-colour K5 avoidance."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import combinations
from typing import Mapping

@dataclass(frozen=True, slots=True)
class CNFFormula:
    """Deterministic DIMACS-compatible CNF and its edge-variable map."""
    vertices: int
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]
    @property
    def variable_count(self) -> int:
        return len(self.variables)
    @property
    def clause_count(self) -> int:
        return len(self.clauses)

def _validate_vertices(vertices: int) -> None:
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")

def build_r55_cnf(vertices: int) -> CNFFormula:
    """Build exact CNF; true means red and false means blue."""
    _validate_vertices(vertices)
    edges = tuple(combinations(range(vertices), 2))
    edge_ids = {edge: index + 1 for index, edge in enumerate(edges)}
    clauses: list[tuple[int, ...]] = []
    for five in combinations(range(vertices), 5):
        ids = tuple(edge_ids[edge] for edge in combinations(five, 2))
        clauses.append(tuple(-variable for variable in ids))
        clauses.append(ids)
    return CNFFormula(vertices, edges, tuple(clauses))

def to_dimacs(formula: CNFFormula) -> str:
    """Serialize a formula with stable variable-map comments."""
    lines = [
        "c RRE independent R(5,5) encoding; true=edge red; false=edge blue",
        f"c vertices {formula.vertices}",
    ]
    lines.extend(
        f"c var {index} edge {u} {v}"
        for index, (u, v) in enumerate(formula.variables, start=1)
    )
    lines.append(f"p cnf {formula.variable_count} {formula.clause_count}")
    lines.extend(" ".join(map(str, clause)) + " 0" for clause in formula.clauses)
    return "\n".join(lines) + "\n"

def to_smt2(vertices: int) -> str:
    """Emit the Boolean constraints directly in SMT-LIB2."""
    _validate_vertices(vertices)
    edges = tuple(combinations(range(vertices), 2))
    names = {edge: f"e_{u}_{v}" for u, v in edges}
    lines = [
        "; RRE independent R(5,5) Boolean SMT encoding",
        "; true=edge red; false=edge blue",
        "(set-logic QF_UF)",
    ]
    lines.extend(f"(declare-fun {name} () Bool)" for name in names.values())
    for five in combinations(range(vertices), 5):
        edge_names = [names[edge] for edge in combinations(five, 2)]
        lines.append("(assert (or " + " ".join(f"(not {name})" for name in edge_names) + "))")
        lines.append("(assert (or " + " ".join(edge_names) + "))")
    lines.extend(["(check-sat)", "(get-model)", ""])
    return "\n".join(lines)

def verify_boolean_model(formula: CNFFormula, assignment: Mapping[int, bool]) -> bool:
    """Check a complete assignment against every clause; never trust solver labels."""
    expected = set(range(1, formula.variable_count + 1))
    if set(assignment) != expected:
        raise ValueError("assignment must define every variable exactly once")
    if any(type(value) is not bool for value in assignment.values()):
        raise TypeError("assignment values must be bool")
    return all(
        any(assignment[abs(literal)] == (literal > 0) for literal in clause)
        for clause in formula.clauses
    )
