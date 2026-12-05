"""Independent Boolean SAT/SMT encodings of two-colour K5 avoidance."""
from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from io import StringIO
from itertools import combinations
from math import comb
from typing import TextIO


@dataclass(frozen=True, slots=True)
class CNFFormula:
    """Deterministic DIMACS-compatible CNF and its edge-variable map."""
    vertices: int
    variables: tuple[tuple[int, int], ...]

    @property
    def variable_count(self) -> int:
        return len(self.variables)

    @property
    def clause_count(self) -> int:
        return 2 * comb(self.vertices, 5) if self.vertices >= 5 else 0

    @property
    def clauses(self) -> Iterator[tuple[int, ...]]:
        """Yield clauses lazily to avoid materializing millions of clauses."""
        edge_ids = {edge: index + 1 for index, edge in enumerate(self.variables)}
        for five in combinations(range(self.vertices), 5):
            ids = tuple(edge_ids[edge] for edge in combinations(five, 2))
            yield tuple(-variable for variable in ids)
            yield ids


def _validate_vertices(vertices: int) -> None:
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")


def build_r55_cnf(vertices: int) -> CNFFormula:
    """Build exact CNF; true means red and false means blue."""
    _validate_vertices(vertices)
    return CNFFormula(vertices, tuple(combinations(range(vertices), 2)))


def write_dimacs(formula: CNFFormula, stream: TextIO) -> None:
    """Stream a DIMACS formula and stable variable-map comments."""
    stream.write("c RRE independent R(5,5) encoding; true=edge red; false=edge blue\n")
    stream.write(f"c vertices {formula.vertices}\n")
    stream.writelines(
        f"c var {index} edge {u} {v}\n"
        for index, (u, v) in enumerate(formula.variables, start=1)
    )
    stream.write(f"p cnf {formula.variable_count} {formula.clause_count}\n")
    stream.writelines(" ".join(map(str, clause)) + " 0\n" for clause in formula.clauses)


def to_dimacs(formula: CNFFormula) -> str:
    """Serialize a formula in memory; use write_dimacs for large instances."""
    stream = StringIO()
    write_dimacs(formula, stream)
    return stream.getvalue()


def write_smt2(vertices: int, stream: TextIO) -> None:
    """Stream the Boolean constraints directly in SMT-LIB2."""
    _validate_vertices(vertices)
    edges = tuple(combinations(range(vertices), 2))
    names = {(u, v): f"e_{u}_{v}" for u, v in edges}
    stream.write("; RRE independent R(5,5) Boolean SMT encoding\n")
    stream.write("; true=edge red; false=edge blue\n")
    stream.write("(set-logic QF_UF)\n")
    stream.writelines(f"(declare-fun {name} () Bool)\n" for name in names.values())
    for five in combinations(range(vertices), 5):
        edge_names = [names[edge] for edge in combinations(five, 2)]
        stream.write("(assert (or " + " ".join(f"(not {name})" for name in edge_names) + "))\n")
        stream.write("(assert (or " + " ".join(edge_names) + "))\n")
    stream.write("(check-sat)\n")


def to_smt2(vertices: int) -> str:
    """Serialize SMT-LIB2 in memory; use write_smt2 for large instances."""
    stream = StringIO()
    write_smt2(vertices, stream)
    return stream.getvalue()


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
