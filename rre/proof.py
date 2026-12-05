"""Independent checker for solver-produced DRUP proofs.

This deliberately small checker accepts additions and optional deletion records.
It uses only unit propagation; it does not trust the producing solver.
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path


def _propagates_to_conflict(
    clauses: Sequence[tuple[int, ...]], assumptions: Sequence[int]
) -> bool:
    assignment: dict[int, bool] = {}

    def assign(literal: int) -> bool:
        variable = abs(literal)
        value = literal > 0
        previous = assignment.get(variable)
        if previous is not None:
            return previous == value
        assignment[variable] = value
        return True

    for literal in assumptions:
        if not assign(literal):
            return True

    changed = True
    while changed:
        changed = False
        for clause in clauses:
            satisfied = False
            unassigned: list[int] = []
            for literal in clause:
                value = assignment.get(abs(literal))
                if value is None:
                    unassigned.append(literal)
                elif value == (literal > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not unassigned:
                return True
            if len(unassigned) == 1:
                if not assign(unassigned[0]):
                    return True
                changed = True
    return False


def verify_drup(
    original_clauses: Iterable[Sequence[int]],
    proof_lines: Iterable[str],
    *,
    variable_count: int,
) -> tuple[bool, str]:
    """Verify a DRUP proof; return (valid, explanation).

    Deletions are safely ignored (retaining clauses only strengthens the
    propagation database). Every added clause must be reverse-unit-propagating,
    and the proof must derive the empty clause.
    """
    if type(variable_count) is not int or variable_count < 0:
        return False, "invalid variable_count"
    database: list[tuple[int, ...]] = []
    for clause in original_clauses:
        normalized = tuple(int(lit) for lit in clause)
        if any(lit == 0 or abs(lit) > variable_count for lit in normalized):
            return False, "original clause contains an invalid literal"
        database.append(normalized)

    derived_empty = False
    additions = 0
    for line_number, raw in enumerate(proof_lines, start=1):
        line = raw.strip()
        if not line or line.startswith(("c", "p")):
            continue
        deleting = line.startswith("d ")
        if deleting:
            line = line[2:].strip()
        try:
            values = [int(token) for token in line.split()]
        except ValueError:
            return False, f"non-integer token on proof line {line_number}"
        if not values or values[-1] != 0:
            return False, f"proof line {line_number} is missing its zero terminator"
        clause_values = values[:-1]
        if any(lit == 0 or abs(lit) > variable_count for lit in clause_values):
            return False, f"invalid literal on proof line {line_number}"
        clause = tuple(clause_values)
        if deleting:
            # Keeping deleted clauses cannot invalidate a subsequent RUP check.
            continue
        assumptions = tuple(-lit for lit in clause)
        if not _propagates_to_conflict(database, assumptions):
            return False, f"clause on proof line {line_number} is not RUP"
        database.append(clause)
        additions += 1
        if not clause:
            derived_empty = True
            break

    if not derived_empty:
        return False, "proof does not derive the empty clause"
    return True, f"verified {additions} DRUP additions and derived the empty clause"



def read_dimacs(path: str | Path) -> tuple[int, list[tuple[int, ...]]]:
    """Read strict DIMACS CNF for independent proof verification."""
    variable_count: int | None = None
    declared_clauses: int | None = None
    clauses: list[tuple[int, ...]] = []
    pending: list[int] = []
    with Path(path).open(encoding="ascii") as stream:
        for line_number, raw in enumerate(stream, start=1):
            line = raw.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                if variable_count is not None:
                    raise ValueError("multiple DIMACS headers")
                fields = line.split()
                if len(fields) != 4 or fields[:2] != ["p", "cnf"]:
                    raise ValueError(f"invalid DIMACS header on line {line_number}")
                variable_count, declared_clauses = int(fields[2]), int(fields[3])
                if variable_count < 0 or declared_clauses < 0:
                    raise ValueError("negative DIMACS dimensions")
                continue
            if variable_count is None:
                raise ValueError("DIMACS clauses precede the header")
            for token in line.split():
                literal = int(token)
                if literal == 0:
                    clauses.append(tuple(pending))
                    pending.clear()
                else:
                    if abs(literal) > variable_count:
                        raise ValueError(f"literal out of range on line {line_number}")
                    pending.append(literal)
    if variable_count is None or declared_clauses is None:
        raise ValueError("missing DIMACS header")
    if pending:
        raise ValueError("unterminated DIMACS clause")
    if len(clauses) != declared_clauses:
        raise ValueError("DIMACS clause count does not match header")
    return variable_count, clauses

def verify_drup_files(cnf_path: str | Path, proof_path: str | Path) -> tuple[bool, str]:
    """Verify a DRUP proof file against a DIMACS CNF file."""
    variable_count, clauses = read_dimacs(cnf_path)
    with Path(proof_path).open(encoding="ascii") as stream:
        return verify_drup(clauses, stream, variable_count=variable_count)
