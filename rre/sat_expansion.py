"""SAT-based exact one-vertex extensions, model enumeration and DRAT checking."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Any

from .canonical import canonicalize_graphs
from .catalog_audit import encode_graph6
from .graph import Graph
from .graph6 import decode_graph6_extended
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

    def dimacs(self, extra_clauses: tuple[tuple[int, ...], ...] = ()) -> bytes:
        clauses = self.clauses + extra_clauses
        lines = [
            "c RRE one-vertex extension; true=red; false=blue",
            f"c source_order {self.source_order}",
            f"c source_graph_sha256 {self.source_graph_sha256}",
        ]
        lines.extend(
            f"c var {i} edge {u} {v}"
            for i, (u, v) in enumerate(self.variables, 1)
        )
        lines.append(f"p cnf {self.variable_count} {len(clauses)}")
        lines.extend(" ".join(map(str, clause)) + " 0" for clause in clauses)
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


def reconstruct_extension(
    core: Graph, formula: ExtensionCNF, assignment: dict[int, bool]
) -> Graph:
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


def enumerate_extension_models(
    core: Graph,
    *,
    solver_name: str = "glucose4",
    conflict_budget: int | None = None,
    max_unique_models: int | None = 100,
    canonicalize: bool = True,
    labelg: str = "labelg",
    produce_proof: bool = True,
    checkpoint_path: str | Path | None = None,
) -> dict[str, Any]:
    """Enumerate distinct one-vertex extensions using a blocking clause per model.

    If the residual formula is UNSAT, the returned proof and DIMACS bytes refer
    to the exact formula including every blocking clause. The caller must run
    verify_drat_proof before recording exhaustive completion.
    """
    if max_unique_models is not None and (
        type(max_unique_models) is not int or max_unique_models < 1
    ):
        raise ValueError("max_unique_models must be a positive integer or None")
    if conflict_budget is not None and (
        type(conflict_budget) is not int or conflict_budget < 1
    ):
        raise ValueError("conflict_budget must be a positive integer or None")

    formula = build_extension_cnf(core)
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError("install the solvers extra to run SAT extensions") from exc

    unique: dict[str, Graph] = {}
    blocking: list[tuple[int, ...]] = []
    raw_models = 0
    checkpoint = Path(checkpoint_path) if checkpoint_path is not None else None
    if checkpoint is not None and checkpoint.exists():
        try:
            saved = json.loads(checkpoint.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("invalid or unreadable SAT enumeration checkpoint") from exc
        if (
            saved.get("schema_version") != 1
            or saved.get("source_graph_sha256") != core.digest()
            or saved.get("formula_sha256") != formula.sha256
            or saved.get("solver") != solver_name
            or saved.get("canonicalize") is not canonicalize
            or saved.get("produce_proof") is not produce_proof
            or saved.get("labelg") != labelg
        ):
            raise ValueError("checkpoint identity does not match this exact SAT task")
        blocking = [tuple(clause) for clause in saved.get("blocking_clauses", [])]
        if any(len(clause) != core.n or any(lit == 0 for lit in clause) for clause in blocking):
            raise ValueError("checkpoint contains malformed blocking clauses")
        raw_models = int(saved.get("raw_models", 0))
        for encoded in saved.get("models_graph6", []):
            child = decode_graph6_extended(encoded.encode("ascii"))
            if child.n != core.n + 1 or find_monochromatic_k5(child) is not None:
                raise ValueError("checkpoint contains an invalid extension graph")
            if canonicalize:
                canonical = canonicalize_graphs(
                    [child], executable=labelg, colour_policy="swap"
                )[0]
                key = canonical.canonical_sha256
                canonical_child = decode_graph6_extended(
                    canonical.canonical_graph6.encode("ascii")
                )
                if find_monochromatic_k5(canonical_child) is not None:
                    raise RuntimeError("canonical representative failed independent K5 validation")
            else:
                key = child.digest()
                canonical_child = child
            unique.setdefault(key, canonical_child)

    def save_checkpoint() -> None:
        if checkpoint is None:
            return
        checkpoint.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": 1,
            "source_graph_sha256": core.digest(),
            "formula_sha256": formula.sha256,
            "solver": solver_name,
            "canonicalize": canonicalize,
            "produce_proof": produce_proof,
            "labelg": labelg,
            "raw_models": raw_models,
            "blocking_clauses": [list(clause) for clause in blocking],
            "models_graph6": [encode_graph6(graph).decode("ascii") for graph in unique.values()],
        }
        temporary = checkpoint.with_suffix(checkpoint.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
        temporary.replace(checkpoint)

    if max_unique_models is not None and len(unique) >= max_unique_models:
        return {
            "status": "MODEL_LIMIT",
            "source_graph_sha256": core.digest(),
            "formula_sha256": formula.sha256,
            "raw_models": raw_models,
            "unique_models": len(unique),
            "models": list(unique.values()),
            "blocking_clauses": len(blocking),
            "proof": None,
            "dimacs": None,
            "proof_status": "checkpoint_reached_model_limit",
        }

    with Solver(
        name=solver_name,
        bootstrap_with=formula.clauses,
        with_proof=produce_proof,
    ) as solver:
        for clause in blocking:
            solver.add_clause(list(clause))
        while True:
            if conflict_budget is None:
                result = solver.solve()
            else:
                solver.conf_budget(conflict_budget)
                result = solver.solve_limited(expect_interrupt=True)

            if result is False:
                proof_lines = solver.get_proof() if produce_proof else None
                proof_bytes = (
                    ("\n".join(proof_lines) + "\n").encode("ascii")
                    if proof_lines is not None else None
                )
                final_dimacs = formula.dimacs(tuple(blocking))
                return {
                    "status": "ENUMERATION_EXHAUSTIVE_UNVERIFIED",
                    "source_graph_sha256": core.digest(),
                    "formula_sha256": formula.sha256,
                    "enumeration_dimacs_sha256": hashlib.sha256(final_dimacs).hexdigest(),
                    "variables": formula.variable_count,
                    "base_clauses": formula.clause_count,
                    "blocking_clauses": len(blocking),
                    "raw_models": raw_models,
                    "unique_models": len(unique),
                    "models": list(unique.values()),
                    "proof": proof_bytes,
                    "dimacs": final_dimacs,
                    "proof_status": "requires_external_DRAT_check" if proof_bytes else "not_produced",
                }
            if result is None:
                return {
                    "status": "UNKNOWN",
                    "source_graph_sha256": core.digest(),
                    "formula_sha256": formula.sha256,
                    "raw_models": raw_models,
                    "unique_models": len(unique),
                    "models": list(unique.values()),
                    "blocking_clauses": len(blocking),
                    "proof": None,
                    "dimacs": None,
                    "proof_status": "inconclusive",
                }

            model = solver.get_model()
            if model is None:
                raise RuntimeError("SAT solver returned SAT without a model")
            assignment = {
                abs(literal): literal > 0
                for literal in model
                if abs(literal) <= core.n
            }
            child = reconstruct_extension(core, formula, assignment)
            raw_models += 1

            if canonicalize:
                canonical = canonicalize_graphs(
                    [child], executable=labelg, colour_policy="swap"
                )[0]
                key = canonical.canonical_sha256
            else:
                key = child.digest()
            unique.setdefault(key, child)

            # Block this exact Boolean assignment, including models that were
            # isomorphic to an earlier representative.
            clause = tuple(
                -(index) if assignment[index] else index
                for index in range(1, core.n + 1)
            )
            blocking.append(clause)
            solver.add_clause(list(clause))
            save_checkpoint()

            if max_unique_models is not None and len(unique) >= max_unique_models:
                return {
                    "status": "MODEL_LIMIT",
                    "source_graph_sha256": core.digest(),
                    "formula_sha256": formula.sha256,
                    "raw_models": raw_models,
                    "unique_models": len(unique),
                    "models": list(unique.values()),
                    "blocking_clauses": len(blocking),
                    "proof": None,
                    "dimacs": None,
                    "proof_status": "enumeration_not_complete",
                }


def verify_drat_proof(
    dimacs: bytes,
    proof: bytes,
    *,
    checker: str = "drat-trim",
    timeout_seconds: int = 600,
) -> dict[str, Any]:
    """Verify a proof against the exact supplied DIMACS bytes using DRAT-trim."""
    resolved = shutil.which(checker)
    candidate = Path(checker)
    if resolved is None and candidate.is_file():
        resolved = str(candidate.resolve())
    if resolved is None:
        raise RuntimeError(f"DRAT-trim executable not found: {checker!r}")
    with tempfile.TemporaryDirectory(prefix="rre-drat-") as directory:
        cnf_path = Path(directory) / "formula.cnf"
        proof_path = Path(directory) / "proof.drat"
        cnf_path.write_bytes(dimacs)
        proof_path.write_bytes(proof)
        completed = subprocess.run(
            [resolved, str(cnf_path), str(proof_path)],
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
    output = completed.stdout + completed.stderr
    verified = completed.returncode == 0 and "VERIFIED" in output.upper()
    return {
        "verified": verified,
        "checker": resolved,
        "returncode": completed.returncode,
        "output_tail": output[-4000:],
        "dimacs_sha256": hashlib.sha256(dimacs).hexdigest(),
        "proof_sha256": hashlib.sha256(proof).hexdigest(),
    }


def solve_extension(
    core: Graph, *, solver_name: str = "glucose4", conflict_budget: int | None = None
) -> dict[str, Any]:
    """Run one SAT query; solver UNSAT is explicitly not proof-verified."""
    formula = build_extension_cnf(core)
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError("install the solvers extra to run SAT extensions") from exc
    if conflict_budget is not None and (
        type(conflict_budget) is not int or conflict_budget < 1
    ):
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
            return {
                **common, "status": "SAT", "graph": child,
                "graph_sha256": child.digest(), "independent_validation": "PASS",
                "proof_status": "not_applicable",
            }
        if result is False:
            return {
                **common, "status": "UNSAT_UNVERIFIED",
                "proof_status": "external_DRAT_check_required",
            }
        return {**common, "status": "UNKNOWN", "proof_status": "none"}
