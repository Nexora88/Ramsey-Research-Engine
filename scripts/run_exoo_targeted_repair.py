"""Targeted SAT repair of the archived energy-12 and energy-13 Exoo K43 seeds."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import itertools
import json
import platform
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

from rre.graph import Graph
from rre.sat import build_r55_cnf, verify_boolean_model
from rre.verify import verify_graph

SOLVERS = ("glucose4", "cadical195", "kissat404")
SOLVER_VERSIONS = {"glucose4": "Glucose 4", "cadical195": "CaDiCaL 1.9.5", "kissat404": "Kissat 4.0.4"}
SEED_FILES = {
    "energy-12": "exoo-same-flips-plus-21-22.json",
    "energy-13": "exoo-same-flips-no-deletion.json",
}


def load_seed(path: Path) -> tuple[dict[str, Any], Graph]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("vertices", 43) != 43:
        raise ValueError(f"{path}: expected a 43-vertex seed")
    graph = Graph.from_edges(43, data["red_edges"])
    if data.get("graph_sha256") != graph.digest():
        raise ValueError(f"{path}: seed graph SHA-256 mismatch")
    return data, graph


def enumerate_violations(graph: Graph) -> tuple[list[dict[str, Any]], list[int]]:
    red = graph.adjacency
    full = (1 << graph.n) - 1
    blue = tuple((~row) & full & ~(1 << i) for i, row in enumerate(red))
    violations: list[dict[str, Any]] = []
    critical: set[int] = set()
    for vertices in itertools.combinations(range(graph.n), 5):
        mask = sum(1 << vertex for vertex in vertices)
        color = None
        if all((red[v] & mask).bit_count() == 4 for v in vertices):
            color = "red"
        elif all((blue[v] & mask).bit_count() == 4 for v in vertices):
            color = "blue"
        if color is not None:
            violations.append({"color": color, "vertices": list(vertices)})
            critical.update(vertices)
    return violations, sorted(critical)


def make_instance(graph: Graph) -> tuple[Any, list[tuple[int, ...]], list[tuple[int, int]], list[int]]:
    _violations, critical = enumerate_violations(graph)
    critical_set = set(critical)
    formula = build_r55_cnf(43, symmetry_breaking=False)
    free_edges = [edge for edge in formula.variables if edge[0] in critical_set or edge[1] in critical_set]
    free_set = set(free_edges)
    fixed_literals = [
        (index if graph.adjacency[u] & (1 << v) else -index)
        for index, (u, v) in enumerate(formula.variables, start=1)
        if (u, v) not in free_set
    ]
    clauses: list[tuple[int, ...]] = list(formula.clauses)
    clauses.extend((literal,) for literal in fixed_literals)
    return formula, clauses, free_edges, fixed_literals


def write_cnf(path: Path, formula: Any, clauses: list[tuple[int, ...]], critical: list[int]) -> None:
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write("c RRE energy-targeted K43 repair; true=red; false=blue\n")
        stream.write("c fixed edges outside the critical-vertex incident set retain seed colours\n")
        stream.write("c critical_vertices " + " ".join(map(str, critical)) + "\n")
        stream.write(f"p cnf {formula.variable_count} {len(clauses)}\n")
        for clause in clauses:
            stream.write(" ".join(map(str, clause)) + " 0\n")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_one_solver(name: str, clauses: list[tuple[int, ...]], formula: Any,
                   fixed_literals: list[int], output: Path, cnf_path: Path,
                   conflict_limit: int, timeout_seconds: int, checker: str | None) -> dict[str, Any]:
    import psutil
    from pysat.solvers import Solver

    process = psutil.Process()
    rss_before = process.memory_info().rss
    started = time.perf_counter()
    record: dict[str, Any] = {
        "solver": name, "backend_version": SOLVER_VERSIONS[name],
        "python_sat_version": importlib.metadata.version("python-sat"),
        "status": "not_started",
    }
    solver = None
    try:
        try:
            solver = Solver(name=name, bootstrap_with=clauses, with_proof=True)
            record["proof_requested"] = True
        except (TypeError, NotImplementedError):
            solver = Solver(name=name, bootstrap_with=clauses)
            record["proof_requested"] = False
        solver.conf_budget(conflict_limit)
        timed_out = threading.Event()
        timer = threading.Timer(timeout_seconds, lambda: (timed_out.set(), solver.interrupt()))
        timer.start()
        try:
            answer = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        record["timed_out"] = timed_out.is_set()
        record["elapsed_seconds"] = time.perf_counter() - started
        record["rss_before_bytes"] = rss_before
        record["rss_after_bytes"] = process.memory_info().rss
        record["rss_delta_bytes"] = record["rss_after_bytes"] - rss_before
        record["status"] = "sat" if answer is True else (
            "unsat_uncertified" if answer is False else (
                "timeout" if timed_out.is_set() else "unknown"
            )
        )
        try:
            record["statistics"] = solver.accum_stats()
            record["conflicts"] = record["statistics"].get("conflicts")
        except (AttributeError, NotImplementedError):
            record["statistics"] = None
            record["conflicts"] = None
        if answer is True:
            model = solver.get_model()
            if model is None:
                raise RuntimeError("SAT result without a model")
            assignment = {
                abs(literal): literal > 0 for literal in model
                if abs(literal) <= formula.variable_count
            }
            complete = len(assignment) == formula.variable_count
            model_ok = complete and verify_boolean_model(formula, assignment)
            fixed_ok = all(assignment[abs(lit)] == (lit > 0) for lit in fixed_literals)
            if not model_ok or not fixed_ok:
                raise RuntimeError("SAT model failed CNF or fixed-edge verification")
            red_edges = [
                edge for index, edge in enumerate(formula.variables, start=1)
                if assignment[index]
            ]
            candidate = Graph.from_edges(43, red_edges)
            verification = verify_graph(candidate)
            record["full_graph_verification"] = verification
            record["model_verified"] = bool(verification["valid"])
            model_path = output / f"{name}.model.json"
            model_path.write_text(json.dumps({
                "schema": "rre.targeted-repair-model", "assignment": {
                    str(k): v for k, v in sorted(assignment.items())
                }, "red_edges": red_edges, "graph_sha256": candidate.digest(),
                "verification": verification,
            }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            record["model_path"] = model_path.name
            record["model_sha256"] = sha256(model_path)
            if not verification["valid"]:
                record["status"] = "sat_model_rejected"
        elif answer is False:
            try:
                proof = solver.get_proof()
            except (AttributeError, NotImplementedError):
                proof = None
            if proof:
                proof_path = output / f"{name}.drup"
                proof_path.write_text("\n".join(proof) + "\n", encoding="ascii")
                record["proof_path"] = proof_path.name
                record["proof_sha256"] = sha256(proof_path)
                if checker:
                    checked = subprocess.run(
                        [checker, str(cnf_path), str(proof_path)],
                        capture_output=True, text=True, timeout=timeout_seconds, check=False,
                    )
                    output_text = checked.stdout + checked.stderr
                    record["drat_trim_returncode"] = checked.returncode
                    record["drat_trim_verified"] = (
                        checked.returncode == 0 and "s VERIFIED" in output_text
                    )
                    record["drat_trim_output"] = output_text[-4000:]
                    record["status"] = (
                        "unsat_certified" if record["drat_trim_verified"]
                        else "unsat_proof_unverified"
                    )
                else:
                    record["status"] = "unsat_proof_unverified"
                    record["proof_checker"] = "drat-trim unavailable"
            else:
                record["proof_status"] = "not_emitted_or_unsupported"
        return record
    except (ImportError, RuntimeError, ValueError, TypeError, OSError,
            NotImplementedError, AttributeError, subprocess.TimeoutExpired) as exc:
        record["status"] = "backend_error"
        record["error"] = f"{type(exc).__name__}: {exc}"
        record["elapsed_seconds"] = time.perf_counter() - started
        return record
    finally:
        if solver is not None:
            solver.delete()



def run_kissat(kissat: str, clauses: list[tuple[int, ...]], formula: Any,
               fixed_literals: list[int], output: Path, cnf_path: Path,
               conflict_limit: int, timeout_seconds: int,
               checker: str | None) -> dict[str, Any]:
    """Run native Kissat CLI; python-sat does not expose a kissat404 backend."""
    import psutil

    proof_path = output / "kissat404.drat"
    command = [kissat, "--no-binary", f"--conflicts={conflict_limit}",
               str(cnf_path), str(proof_path)]
    started = time.perf_counter()
    record: dict[str, Any] = {
        "solver": "kissat404", "backend_version": "Kissat 4.0.4",
        "python_sat_version": importlib.metadata.version("python-sat"),
        "command": command, "status": "not_started",
        "proof_requested": True,
    }
    process = None
    peak_rss = 0
    try:
        process = subprocess.Popen(command, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True)
        child = psutil.Process(process.pid)
        timed_out = False
        while process.poll() is None:
            try:
                peak_rss = max(peak_rss, child.memory_info().rss)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
            if time.perf_counter() - started >= timeout_seconds:
                timed_out = True
                process.kill()
                break
            time.sleep(0.2)
        stdout, _ = process.communicate()
        record["elapsed_seconds"] = time.perf_counter() - started
        record["peak_rss_bytes"] = peak_rss
        record["timed_out"] = timed_out
        record["returncode"] = process.returncode
        record["solver_output_tail"] = stdout[-6000:]
        if timed_out:
            record["status"] = "timeout"
            return record
        if process.returncode == 10 or "s SATISFIABLE" in stdout:
            model_literals = []
            for line in stdout.splitlines():
                stripped = line.strip()
                if stripped.startswith("v "):
                    model_literals.extend(int(x) for x in stripped[2:].split()
                                          if x not in {"0"})
            assignment = {abs(lit): lit > 0 for lit in model_literals}
            complete = len(assignment) == formula.variable_count
            model_ok = complete and verify_boolean_model(formula, assignment)
            fixed_ok = model_ok and all(
                assignment[abs(lit)] == (lit > 0) for lit in fixed_literals
            )
            if not model_ok or not fixed_ok:
                record["status"] = "sat_model_rejected"
                record["error"] = "Kissat model incomplete or failed CNF/fixed-edge verification"
                return record
            red_edges = [edge for index, edge in enumerate(formula.variables, 1)
                         if assignment[index]]
            candidate = Graph.from_edges(43, red_edges)
            verification = verify_graph(candidate)
            record["full_graph_verification"] = verification
            record["model_verified"] = bool(verification["valid"])
            record["status"] = "sat" if verification["valid"] else "sat_model_rejected"
            model_path = output / "kissat404.model.json"
            model_path.write_text(json.dumps({
                "schema": "rre.targeted-repair-model",
                "assignment": {str(k): v for k, v in sorted(assignment.items())},
                "red_edges": red_edges, "graph_sha256": candidate.digest(),
                "verification": verification,
            }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            record["model_path"] = model_path.name
            record["model_sha256"] = sha256(model_path)
            return record
        if process.returncode == 20 or "s UNSATISFIABLE" in stdout:
            if proof_path.exists() and proof_path.stat().st_size and checker:
                checked = subprocess.run([checker, str(cnf_path), str(proof_path)],
                                         capture_output=True, text=True,
                                         timeout=timeout_seconds, check=False)
                checked_text = checked.stdout + checked.stderr
                record["proof_path"] = proof_path.name
                record["proof_sha256"] = sha256(proof_path)
                record["drat_trim_returncode"] = checked.returncode
                record["drat_trim_verified"] = (
                    checked.returncode == 0 and "s VERIFIED" in checked_text
                )
                record["drat_trim_output"] = checked_text[-4000:]
                record["status"] = ("unsat_certified" if record["drat_trim_verified"]
                                    else "unsat_proof_unverified")
            else:
                record["status"] = "unsat_uncertified"
                record["proof_status"] = "missing proof or checker"
            return record
        record["status"] = "unknown"
        record["termination"] = "Kissat stopped without a SAT/UNSAT result (for example, conflict budget exhausted)"
        return record
    except (OSError, subprocess.TimeoutExpired, ImportError, ValueError) as exc:
        record["status"] = "backend_error"
        record["error"] = f"{type(exc).__name__}: {exc}"
        record["elapsed_seconds"] = time.perf_counter() - started
        return record
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()


def _write_checkpoint(path: Path, checkpoint: dict[str, Any]) -> None:
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    temporary.replace(path)

def run_campaign(artifact_dir: Path, output: Path, conflict_limit: int,
                 timeout_seconds: int, checker: str | None, kissat: str,
                 resume: bool = False, seed: str | None = None) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    checkpoint_path = output / 'campaign.checkpoint.json'
    config = {'conflict_limit_per_solver': conflict_limit,
              'timeout_seconds_per_solver': timeout_seconds,
              'solver_order': list(SOLVERS), 'solver_versions': SOLVER_VERSIONS, 'seed': seed}
    if resume and checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding='utf-8'))
        if checkpoint.get('schema') != 'rre.exoo-targeted-repair-checkpoint.v1':
            raise ValueError('Unsupported checkpoint schema; start a fresh run')
        if checkpoint.get('config') != config:
            raise ValueError('Checkpoint budget/solver configuration differs; use a fresh run')
    else:
        checkpoint = {'schema': 'rre.exoo-targeted-repair-checkpoint.v1',
                      'config': config, 'status': 'running', 'cnf_sha256': {}, 'completed': {}}
        _write_checkpoint(checkpoint_path, checkpoint)
    reports = []
    if seed is not None and seed not in SEED_FILES:
        raise ValueError(f'Unknown seed selection: {seed}')
    selected_seeds = {label: filename for label, filename in SEED_FILES.items()
                      if seed is None or label == seed}
    for label, filename in selected_seeds.items():
        seed_data, graph = load_seed(artifact_dir / filename)
        violations, critical = enumerate_violations(graph)
        formula, clauses, free_edges, fixed_literals = make_instance(graph)
        expected_energy = seed_data.get('energy', seed_data.get('best_energy'))
        if len(violations) != expected_energy:
            raise ValueError(f'{label}: expected energy {expected_energy}, got {len(violations)}')
        seed_out = output / label
        seed_out.mkdir(parents=True, exist_ok=True)
        violation_path = seed_out / 'violations.json'
        violation_path.write_text(json.dumps({
            'seed_graph_sha256': graph.digest(), 'energy': len(violations),
            'violations': violations, 'critical_vertices': critical,
            'critical_vertex_count': len(critical),
            'free_edges': [list(edge) for edge in free_edges],
            'free_edge_count': len(free_edges), 'fixed_edge_count': len(fixed_literals)
        }, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        cnf_path = seed_out / 'targeted-k43.cnf'
        write_cnf(cnf_path, formula, clauses, critical)
        cnf_hash = sha256(cnf_path)
        previous_hash = checkpoint['cnf_sha256'].get(label)
        if previous_hash is not None and previous_hash != cnf_hash:
            raise ValueError(f'{label}: checkpoint CNF hash mismatch')
        checkpoint['cnf_sha256'][label] = cnf_hash
        results = []
        for name in SOLVERS:
            key = label + ':' + name
            prior = checkpoint['completed'].get(key) if resume else None
            if prior is not None:
                results.append(prior)
                continue
            result = (
                run_kissat(kissat, clauses, formula, fixed_literals, seed_out, cnf_path,
                           conflict_limit, timeout_seconds, checker)
                if name == 'kissat404' else
                run_one_solver(name, clauses, formula, fixed_literals, seed_out, cnf_path,
                               conflict_limit, timeout_seconds, checker)
            )
            result['cnf_sha256'] = cnf_hash
            checkpoint['completed'][key] = result
            checkpoint['status'] = 'running'
            _write_checkpoint(checkpoint_path, checkpoint)
            results.append(result)
        reports.append({
            'seed': label, 'energy': len(violations), 'seed_graph_sha256': graph.digest(),
            'violations_path': violation_path.name, 'violations_sha256': sha256(violation_path),
            'critical_vertices': critical, 'critical_vertex_count': len(critical),
            'free_edge_count': len(free_edges), 'fixed_edge_count': len(fixed_literals),
            'cnf_path': cnf_path.name, 'cnf_sha256': cnf_hash,
            'variables': formula.variable_count, 'clauses': len(clauses),
            'same_cnf_all_solvers': all(item.get('cnf_sha256') == cnf_hash for item in results),
            'results': results,
            'interpretation': ('This CNF frees every edge incident to a vertex in the union of '
                'all seed monochromatic-K5 violations and fixes every other edge to its seed colour. '
                'UNSAT excludes only this constrained repair neighbourhood; it is not an unrestricted K43 UNSAT proof.')
        })
    report = {
        'schema': 'rre.exoo-energy-targeted-repair', 'schema_version': 2,
        'pysat_version': importlib.metadata.version('python-sat'),
        'python_version': platform.python_version(), 'platform': platform.platform(),
        'conflict_limit_per_solver': conflict_limit, 'timeout_seconds_per_solver': timeout_seconds,
        'solver_order': list(SOLVERS), 'seeds': reports, 'checkpoint_path': checkpoint_path.name,
        'resume_semantics': ('Completed solver/seed units are checkpointed atomically and reused on restart. '
            'If a process stops inside a solver call, that in-flight call restarts from its beginning; '
            'solver-internal search state is not serialized.')
    }
    report_path = output / 'campaign-report.json'
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    checkpoint['status'] = 'complete'
    checkpoint['report_sha256'] = sha256(report_path)
    _write_checkpoint(checkpoint_path, checkpoint)
    manifest = {str(path.relative_to(output)): sha256(path) for path in sorted(output.rglob('*'))
                if path.is_file() and path.name != 'sha256-manifest.json'}
    (output / 'sha256-manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("exoo-targeted-repair-run"))
    parser.add_argument("--conflict-limit", type=int, default=100_000)
    parser.add_argument("--timeout-seconds", type=int, default=900)
    parser.add_argument("--drat-trim", default=shutil.which("drat-trim"))
    parser.add_argument("--kissat", required=True)
    parser.add_argument("--seed", choices=tuple(SEED_FILES), default=None,
                        help="Run one seed; use separate jobs to run both seeds in parallel")
    parser.add_argument("--resume", action="store_true",
                        help="Resume from the atomic solver/seed checkpoint in output-dir")
    args = parser.parse_args()
    report = run_campaign(args.artifact_dir, args.output_dir, args.conflict_limit,
                          args.timeout_seconds, args.drat_trim, args.kissat, args.resume, args.seed)
    if any(item["status"] == "backend_error" for seed in report["seeds"]
           for item in seed["results"]):
        raise SystemExit(3)


if __name__ == "__main__":
    main()
