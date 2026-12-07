"""Proof-preserving, data-guided cube-and-conquer for unrestricted K43.

The guidance score only orders split variables. Every Boolean assignment to
the selected variables is enumerated exactly once; the base CNF is never
weakened, and global UNSAT requires an external DRAT-trim check for every cube.
"""
from __future__ import annotations

import itertools
import json
import time
from collections import Counter
from pathlib import Path
from typing import Any

from .catalog_audit import encode_graph6
from .extension import load_mckay_cores
from .graph import Graph
from .sat import build_r55_cnf, verify_boolean_model, write_dimacs
from .solvers import _PeakRSS
from .verify import verify_graph


def critical_edge_scores(core: Graph) -> dict[tuple[int, int], int]:
    """Count 9-of-10 monochromatic K5 near-cliques by their unique minority edge."""
    from itertools import combinations

    scores: Counter[tuple[int, int]] = Counter()
    for five in combinations(range(core.n), 5):
        edges = tuple(combinations(five, 2))
        red = [edge for edge in edges if core.adjacency[edge[0]] & (1 << edge[1])]
        if len(red) == 9:
            minority = next(edge for edge in edges if edge not in red)
            scores[minority] += 1
        elif len(red) == 1:
            scores[red[0]] += 1
    return dict(scores)


def rank_k43_split_variables(core: Graph) -> list[tuple[int, int]]:
    """Rank all 903 K43 variables by McKay-core near-K5 pressure, deterministically.

    The 42-core's labels define a heuristic coordinate frame only. The new
    vertex's incident variables inherit endpoint-average pressure. This is
    a branching prior, not a constraint or a mathematical assumption.
    """
    if core.n != 42:
        raise ValueError("the guidance seed must be a 42-vertex core")
    scores = critical_edge_scores(core)
    endpoint_pressure = [
        sum(scores.get((min(u, v), max(u, v)), 0) for v in range(core.n) if v != u)
        for u in range(core.n)
    ]
    variables = list(itertools.combinations(range(43), 2))

    def score(edge: tuple[int, int]) -> tuple[int, tuple[int, int]]:
        u, v = edge
        if v < 42:
            return scores.get(edge, 0), edge
        new_vertex_pressure = sum(endpoint_pressure) // len(endpoint_pressure)
        return (endpoint_pressure[u] + new_vertex_pressure) // 2, edge

    return sorted(variables, key=lambda edge: (-score(edge)[0], edge))


def enumerate_cubes(
    split_variables: list[tuple[int, int]], depth: int
) -> list[tuple[bool, ...]]:
    """Enumerate a disjoint, exhaustive binary partition over selected edges."""
    if type(depth) is not int or not 0 <= depth <= len(split_variables):
        raise ValueError("depth must be between zero and the number of split variables")
    if len(set(split_variables)) != len(split_variables):
        raise ValueError("split variables must be unique")
    return list(itertools.product((False, True), repeat=depth))


def _cube_literals(
    formula_variables: tuple[tuple[int, int], ...],
    split_variables: list[tuple[int, int]],
    assignment: tuple[bool, ...],
) -> list[int]:
    index = {edge: position + 1 for position, edge in enumerate(formula_variables)}
    return [index[edge] if value else -index[edge]
            for edge, value in zip(split_variables, assignment, strict=True)]


def _write_cube_dimacs(formula: Any, units: list[int], path: Path) -> None:
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write("c RRE unrestricted R(5,5) cube; true=edge red; false=edge blue\n")
        stream.write(f"c vertices {formula.vertices}\n")
        stream.write(f"c cube_units {' '.join(map(str, units))}\n")
        stream.write(f"p cnf {formula.variable_count} {formula.clause_count + len(units)}\n")
        for clause in formula.clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")
        for literal in units:
            stream.write(f"{literal} 0\n")


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_ai_guided_k43(
    output_dir: str | Path,
    *,
    cube_depth: int = 4,
    conflict_budget_per_cube: int = 100_000_000,
    drat_trim_checker: str | Path | None = None,
    resume: bool = True,
    cube_indices: list[int] | None = None,
) -> dict[str, Any]:
    """Run exhaustive disjoint cubes of the unrestricted K43 formula.

    A SAT cube yields a full K43 witness independently checked by RRE.
    Global UNSAT is reported only if every cube's proof is accepted by the
    supplied external DRAT-trim checker. Any timeout/UNKNOWN/missing proof is
    inconclusive.
    """
    if type(cube_depth) is not int or not 0 <= cube_depth <= 10:
        raise ValueError("cube_depth must be in [0, 10]")
    if type(conflict_budget_per_cube) is not int or conflict_budget_per_cube < 0:
        raise ValueError("conflict budget must be non-negative")
    if drat_trim_checker is None:
        raise ValueError("a DRAT-trim checker is required for any global UNSAT claim")

    from pysat.formula import CNF
    from pysat.solvers import Glucose4

    from .external_proof import verify_with_drat_trim
    from .proof import verify_drup
    from .solvers import _require_distribution_version, sha256_file

    _require_distribution_version("python-sat", "1.8.dev24")
    _require_distribution_version("psutil", "6.1.1")
    cores = load_mckay_cores()
    seed = cores[0]
    split_variables = rank_k43_split_variables(seed)[:cube_depth]
    cubes = enumerate_cubes(split_variables, cube_depth)
    if cube_indices is not None:
        if not cube_indices or len(set(cube_indices)) != len(cube_indices):
            raise ValueError("cube_indices must be a non-empty list of unique indices")
        if any(type(index) is not int or index < 0 or index >= len(cubes) for index in cube_indices):
            raise ValueError("cube index is outside the exhaustive partition")
        selected_cubes = set(cube_indices)
    else:
        selected_cubes = set(range(len(cubes)))
    formula = build_r55_cnf(43, symmetry_breaking=False)
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    base_cnf_path = root / "r55-43-unrestricted.cnf"
    if not base_cnf_path.exists():
        with base_cnf_path.open("w", encoding="ascii", newline="\n") as stream:
            write_dimacs(formula, stream)
    formula_sha256 = sha256_file(base_cnf_path)
    checkpoint_path = root / "checkpoint.json"
    manifest = {
        "schema": "rre.ai-guided-exact-k43-cube-manifest/v1",
        "vertices": 43,
        "cube_depth": cube_depth,
        "cube_count": len(cubes),
        "formula_sha256": formula_sha256,
        "split_variables": [list(edge) for edge in split_variables],
        "cubes": [
            {"cube_id": f"cube-{i:04d}", "index": i, "assignment": list(assignment)}
            for i, assignment in enumerate(cubes)
        ],
    }
    _atomic_json(root / "cube_manifest.json", manifest)
    checkpoint: dict[str, Any] = {
        "schema": "rre.ai-guided-exact-k43/v1",
        "vertices": 43,
        "formula": "unrestricted; no structural constraints; no symmetry breaking",
        "cube_depth": cube_depth,
        "split_variables": [list(edge) for edge in split_variables],
        "source_core_sha256": seed.digest(),
        "formula_sha256": formula_sha256,
        "cubes": {},
    }
    if resume and checkpoint_path.exists():
        prior = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if (prior.get("schema") != checkpoint["schema"]
                or prior.get("split_variables") != checkpoint["split_variables"]
                or prior.get("source_core_sha256") != seed.digest()
                or prior.get("formula_sha256") != formula_sha256):
            raise ValueError("checkpoint does not match the current formula/branch policy")
        checkpoint = prior
    cube_results: dict[str, Any] = checkpoint["cubes"]
    # Persist the campaign metadata before any long solver call. A worker killed
    # during solving can then upload a manifest plus a durable "running" record.
    _atomic_json(checkpoint_path, checkpoint)
    started_all = time.perf_counter()
    sat_witness: dict[str, Any] | None = None

    for cube_index, assignment in enumerate(cubes):
        if cube_index not in selected_cubes:
            continue
        cube_id = f"cube-{cube_index:04d}"
        previous = cube_results.get(cube_id)
        if isinstance(previous, dict) and previous.get("terminal"):
            if previous.get("status") == "sat":
                sat_witness = previous
                break
            continue

        units = _cube_literals(formula.variables, split_variables, assignment)
        work = root / cube_id
        work.mkdir(parents=True, exist_ok=True)
        cnf_path = work / "cube.cnf"
        proof_path = work / "cube.drup"
        model_path = work / "witness.graph6"
        proof_path.unlink(missing_ok=True)
        model_path.unlink(missing_ok=True)

        previous_attempt = cube_results.get(cube_id, {})
        attempt_number = int(previous_attempt.get("attempt", 0)) + 1
        running_record = {
            "cube_id": cube_id,
            "cube_assignment": list(assignment),
            "unit_literals": units,
            "status": "running",
            "terminal": False,
            "attempt": attempt_number,
            "conflict_budget": conflict_budget_per_cube,
            "formula_variables": formula.variable_count,
            "formula_clauses": formula.clause_count,
            "formula_sha256": formula_sha256,
            "proof_verified_internal": None,
            "proof_verified_external": None,
        }
        cube_results[cube_id] = running_record
        _atomic_json(checkpoint_path, checkpoint)

        started = time.perf_counter()
        with _PeakRSS() as memory, Glucose4(with_proof=True) as solver:
            parsed = CNF(from_file=str(base_cnf_path))
            solver.append_formula(parsed.clauses)
            solver.append_formula([[literal] for literal in units])
            if conflict_budget_per_cube:
                solver.conf_budget(conflict_budget_per_cube)
                answer = solver.solve_limited(expect_interrupt=True)
            else:
                answer = solver.solve()
            model = solver.get_model() if answer is True else None
            proof_lines = solver.get_proof() if answer is False else None
        elapsed = time.perf_counter() - started
        status = "unknown" if answer is None else ("sat" if answer else "unsat")
        record: dict[str, Any] = {
            "cube_id": cube_id,
            "cube_assignment": list(assignment),
            "unit_literals": units,
            "status": status,
            "terminal": False,
            "attempt": attempt_number,
            "elapsed_seconds": elapsed,
            "peak_rss_bytes": memory.peak,
            "conflict_budget": conflict_budget_per_cube,
            "formula_variables": formula.variable_count,
            "formula_clauses": formula.clause_count,
            "formula_sha256": formula_sha256,
            "proof_verified_internal": None,
            "proof_verified_external": None,
        }

        if model is not None:
            values = {i: False for i in range(1, formula.variable_count + 1)}
            values.update({abs(lit): lit > 0 for lit in model
                           if abs(lit) <= formula.variable_count})
            if not verify_boolean_model(formula, values):
                raise RuntimeError(f"{cube_id}: solver model violates unrestricted base CNF")
            red_edges = [edge for i, edge in enumerate(formula.variables, start=1) if values[i]]
            graph = Graph.from_edges(43, red_edges)
            graph_check = verify_graph(graph)
            if not graph_check["valid"]:
                raise RuntimeError(f"{cube_id}: K43 model failed independent RRE verification")
            model_path.write_bytes(encode_graph6(graph) + b"\n")
            record.update({
                "terminal": True,
                "graph_sha256": graph.digest(),
                "graph6_path": str(model_path),
                "graph6_sha256": sha256_file(model_path),
                "verification": graph_check,
            })
            sat_witness = record
        elif answer is False and proof_lines:
            _write_cube_dimacs(formula, units, cnf_path)
            internal_ok, internal_message = verify_drup(
                itertools.chain(formula.clauses, ((literal,) for literal in units)),
                proof_lines, variable_count=formula.variable_count,
            )
            record["proof_verified_internal"] = internal_ok
            record["proof_internal_message"] = internal_message
            proof_path.write_text("\n".join(proof_lines) + "\n", encoding="ascii")
            record["proof_sha256"] = sha256_file(proof_path)
            record["cube_cnf_sha256"] = sha256_file(cnf_path)
            if internal_ok:
                external = verify_with_drat_trim(
                    cnf_path, proof_path, drat_trim_checker, timeout_seconds=3600
                )
                record["proof_verified_external"] = bool(external["verified"])
                record["external_checker"] = external
                record["terminal"] = bool(external["verified"])
        record["cube_runtime_seconds"] = time.perf_counter() - started
        cube_results[cube_id] = record
        _atomic_json(checkpoint_path, checkpoint)
        if sat_witness is not None:
            break

    all_terminal_unsat = (
        len(cube_results) == len(cubes)
        and all(cube_results.get(f"cube-{i:04d}", {}).get("status") == "unsat"
                and cube_results.get(f"cube-{i:04d}", {}).get("proof_verified_external") is True
                for i in range(len(cubes)))
    )
    global_status = "sat" if sat_witness is not None else ("unsat" if all_terminal_unsat else "unknown")
    result = {
        "schema": checkpoint["schema"],
        "status": global_status,
        "vertices": 43,
        "variables": formula.variable_count,
        "clauses": formula.clause_count,
        "formula_sha256": formula_sha256,
        "cube_depth": cube_depth,
        "cube_count": len(cubes),
        "completed_cubes": len(cube_results),
        "selected_cube_indices": sorted(selected_cubes),
        "sat_witness": sat_witness,
        "all_unsat_proofs_externally_verified": all_terminal_unsat,
        "elapsed_seconds": time.perf_counter() - started_all,
        "split_variables": [list(edge) for edge in split_variables],
        "branch_policy": (
            "McKay source record 1: count 9-of-10 monochromatic K5 near-cliques "
            "by minority edge; rank descending; use endpoint pressure for new-vertex edges"
        ),
        "checkpoint": str(checkpoint_path),
        "interpretation": (
            "SAT is accepted only with an RRE-verified full K43 witness. UNSAT is "
            "accepted only after every disjoint cube is externally DRAT-trim verified. "
            "Any incomplete cube, UNKNOWN, timeout, missing proof, or failed proof "
            "check leaves the global result UNKNOWN."
        ),
    }
    _atomic_json(root / "campaign.result.json", result)
    return result
