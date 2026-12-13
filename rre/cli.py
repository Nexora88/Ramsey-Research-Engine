"""Command-line interface for RRE."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any, cast

from .catalog import compare_candidate_to_catalog
from .certificate import export_certificate, import_certificate
from .compare import run_comparison
from .cvc5_solver import run_cvc5, run_cvc5_smt2
from .decision import build_decision_report
from .extension import run_extension_campaign
from .external_alethe import verify_with_carcara
from .external_proof import verify_with_drat_trim
from .graph import Graph
from .graph6 import decode_graph6_catalog
from .native import native_available
from .parallel import parallel_search_r55_candidate
from .proof import verify_drup_files
from .research import run_research_campaign
from .sat import build_r55_cnf, write_dimacs, write_smt2
from .search import search_r55_candidate
from .solvers import run_pysat, run_z3
from .verify import verify_graph


def _emit(value: Any, as_json: bool) -> None:
    print(json.dumps(value, indent=2) if as_json else value)


def main() -> None:
    parser = argparse.ArgumentParser(prog="rre")
    sub = parser.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("verify")
    verify.add_argument("graph")
    verify.add_argument("--json", action="store_true")
    inspect = sub.add_parser("inspect")
    inspect.add_argument("graph")
    inspect.add_argument("--json", action="store_true")
    catalog = sub.add_parser("verify-catalog")
    catalog.add_argument("graph6_file")
    catalog.add_argument("--json", action="store_true")
    compare_catalog = sub.add_parser("compare-catalog")
    compare_catalog.add_argument("--candidate", required=True)
    compare_catalog.add_argument("--catalog", default="data/mckay_r55_42some.graph6")
    compare_catalog.add_argument("--provenance", default="data/mckay_r55_42some.yml")
    compare_catalog.add_argument("--match-sample-limit", type=int, default=100)
    compare_catalog.add_argument("--json", action="store_true")
    decision_report = sub.add_parser("decision-report")
    decision_report.add_argument("--results", required=True)
    decision_report.add_argument("--json", action="store_true")
    bench = sub.add_parser("benchmark")
    bench.add_argument("--json", action="store_true")
    random_graph = sub.add_parser("generate-random")
    random_graph.add_argument("--vertices", type=int, required=True)
    random_graph.add_argument("--seed", type=int, required=True)
    random_graph.add_argument("--probability", type=float, default=0.5)
    random_graph.add_argument("--output", default="random-graph.json")
    random_graph.add_argument("--json", action="store_true")
    search = sub.add_parser("search")
    search.add_argument("--vertices", type=int, required=True)
    search.add_argument("--node-limit", type=int, default=100000)
    search.add_argument("--no-symmetry-breaking", action="store_true")
    search.add_argument("--output", default="candidate.json")
    search.add_argument("--json", action="store_true")
    search_native = sub.add_parser("search-native")
    search_native.add_argument("--vertices", type=int, required=True)
    search_native.add_argument("--node-limit", type=int, default=100000)
    search_native.add_argument("--no-symmetry-breaking", action="store_true")
    search_native.add_argument("--output", default="native-candidate.json")
    search_native.add_argument("--json", action="store_true")
    encode_sat = sub.add_parser("encode-sat")
    encode_sat.add_argument("--vertices", type=int, required=True)
    encode_sat.add_argument("--format", choices=("dimacs", "smt2"), default="dimacs")
    encode_sat.add_argument("--output", default=None)
    encode_sat.add_argument("--json", action="store_true")
    solve_sat = sub.add_parser("solve-sat")
    solve_sat.add_argument("--vertices", type=int, required=True)
    solve_sat.add_argument("--output-dir", default="rre-solver-runs")
    solve_sat.add_argument("--conflict-budget", type=int, default=0)
    solve_sat.add_argument("--json", action="store_true")
    solve_smt = sub.add_parser("solve-smt")
    solve_smt.add_argument("--vertices", type=int, required=True)
    solve_smt.add_argument("--output-dir", default="rre-solver-runs")
    solve_smt.add_argument("--timeout-ms", type=int, default=0)
    solve_smt.add_argument("--json", action="store_true")
    solve_cvc5 = sub.add_parser("solve-cvc5")
    solve_cvc5.add_argument("--vertices", type=int, required=True)
    solve_cvc5.add_argument("--output-dir", default="rre-cvc5-runs")
    solve_cvc5.add_argument("--timeout-ms", type=int, default=0)
    solve_cvc5.add_argument("--json", action="store_true")
    solve_cvc5_smt2 = sub.add_parser("solve-smt2-cvc5")
    solve_cvc5_smt2.add_argument("--smt2", required=True)
    solve_cvc5_smt2.add_argument("--output-dir", default="rre-cvc5-smt-runs")
    solve_cvc5_smt2.add_argument("--timeout-ms", type=int, default=0)
    solve_cvc5_smt2.add_argument("--json", action="store_true")
    compare = sub.add_parser("compare")
    compare.add_argument("--vertices", type=int, required=True)
    compare.add_argument("--output-dir", default="rre-comparison-runs")
    compare.add_argument("--dfs-node-limit", type=int, default=100000)
    compare.add_argument("--native-dfs-node-limit", type=int, default=None)
    compare.add_argument("--sat-conflict-budget", type=int, default=0)
    compare.add_argument("--smt-timeout-ms", type=int, default=0)
    compare.add_argument("--wall-timeout-seconds", type=float, default=300.0)
    compare.add_argument("--json", action="store_true")
    campaign = sub.add_parser("research-campaign")
    campaign.add_argument("--vertices", nargs="+", type=int, default=[43, 44, 45, 46])
    campaign.add_argument("--output-dir", default="rre-r55-research-campaign")
    campaign.add_argument("--dfs-node-limit", type=int, default=100000)
    campaign.add_argument("--native-dfs-node-limit", type=int, default=None)
    campaign.add_argument("--sat-conflict-budget", type=int, default=0)
    campaign.add_argument("--smt-timeout-ms", type=int, default=0)
    campaign.add_argument("--wall-timeout-seconds", type=float, default=300.0)
    campaign.add_argument("--resume", action="store_true")
    campaign.add_argument("--drat-trim-checker", default=None)
    campaign.add_argument("--carcara-checker", default=None)
    campaign.add_argument("--proof-timeout-seconds", type=float, default=3600.0)
    campaign.add_argument("--json", action="store_true")
    extension = sub.add_parser("extend-mckay")
    extension.add_argument("--output-dir", default="rre-mckay-42-to-43")
    extension.add_argument("--limit", type=int, default=328)
    extension.add_argument("--no-resume", action="store_true")
    extension.add_argument("--drat-trim-checker", default=None)
    extension.add_argument("--proof-timeout-seconds", type=float, default=600.0)
    neighborhood_group = extension.add_mutually_exclusive_group()
    neighborhood_group.add_argument(
        "--neighborhood-bounds", dest="neighborhood_bounds", action="store_true",
        help="enable R(4,5,n) degree/edge-interval constraints (benchmark global searches)",
    )
    neighborhood_group.add_argument(
        "--no-neighborhood-bounds", dest="neighborhood_bounds", action="store_false",
        help="use the K4-only fixed-core extension encoding (default)",
    )
    extension.set_defaults(neighborhood_bounds=False)
    extension.add_argument("--json", action="store_true")
    verify_drup_cmd = sub.add_parser("verify-drup")
    verify_drup_cmd.add_argument("--cnf", required=True)
    verify_drup_cmd.add_argument("--proof", required=True)
    verify_drup_cmd.add_argument("--json", action="store_true")
    verify_drat_external = sub.add_parser("verify-drat-external")
    verify_drat_external.add_argument("--cnf", required=True)
    verify_drat_external.add_argument("--proof", required=True)
    verify_drat_external.add_argument("--checker", required=True)
    verify_drat_external.add_argument("--timeout-seconds", type=float, default=3600.0)
    verify_drat_external.add_argument("--json", action="store_true")
    verify_alethe = sub.add_parser("verify-alethe")
    verify_alethe.add_argument("--smt2", required=True)
    verify_alethe.add_argument("--proof", required=True)
    verify_alethe.add_argument("--checker", required=True)
    verify_alethe.add_argument("--timeout-seconds", type=float, default=3600.0)
    verify_alethe.add_argument("--json", action="store_true")
    parallel_search = sub.add_parser("parallel-search")
    parallel_search.add_argument("--vertices", type=int, required=True)
    parallel_search.add_argument("--workers", type=int, default=None)
    parallel_search.add_argument("--prefix-depth", type=int, default=2)
    parallel_search.add_argument("--node-limit-per-task", type=int, default=100000)
    parallel_search.add_argument("--no-symmetry-breaking", action="store_true")
    parallel_search.add_argument("--checkpoint", default="rre-checkpoint.json")
    parallel_search.add_argument("--resume", action="store_true")
    parallel_search.add_argument("--output", default="parallel-candidate.json")
    parallel_search.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if args.command == "compare-catalog":
        candidate = import_certificate(args.candidate)
        result = compare_candidate_to_catalog(
            candidate, catalog_path=args.catalog, provenance_path=args.provenance,
            match_sample_limit=args.match_sample_limit,
        )
        _emit(result, args.json)
    elif args.command == "extend-mckay":
        result = run_extension_campaign(
            args.output_dir, limit=args.limit, resume=not args.no_resume,
            drat_trim_checker=args.drat_trim_checker,
            proof_timeout_seconds=args.proof_timeout_seconds,
            neighborhood_bounds=args.neighborhood_bounds,
        )
        _emit(result, args.json)
    elif args.command == "verify-drat-external":
        result = verify_with_drat_trim(
            args.cnf, args.proof, args.checker,
            timeout_seconds=args.timeout_seconds,
        )
        _emit(result, args.json)
        if not result["verified"]:
            sys.exit(2)
    elif args.command == "verify-alethe":
        result = verify_with_carcara(
            args.smt2, args.proof, args.checker,
            timeout_seconds=args.timeout_seconds,
        )
        _emit(result, args.json)
        if not result["verified"]:
            sys.exit(2)
    elif args.command == "verify-drup":
        valid, message = verify_drup_files(args.cnf, args.proof)
        _emit({"valid": valid, "message": message}, args.json)
        if not valid:
            sys.exit(2)
    elif args.command == "solve-sat":
        if args.vertices < 0 or args.conflict_budget < 0:
            parser.error("vertices and conflict-budget must be non-negative")
        result = run_pysat(args.vertices, args.output_dir, conflict_budget=args.conflict_budget)
        _emit(result.__dict__ if hasattr(result, "__dict__") else {
            field: getattr(result, field) for field in result.__dataclass_fields__
        }, args.json)
    elif args.command == "compare":
        result = run_comparison(
            args.vertices, args.output_dir,
            dfs_node_limit=args.dfs_node_limit,
            native_dfs_node_limit=args.native_dfs_node_limit,
            sat_conflict_budget=args.sat_conflict_budget,
            smt_timeout_ms=args.smt_timeout_ms,
            wall_timeout_seconds=args.wall_timeout_seconds,
        )
        summary = {
            "vertices": result["vertices"],
            "cross_solver_consistent": result["cross_solver_consistent"],
            "manifest_path": result["manifest_path"],
            "runs": {
                engine: {
                    "reported_status": run["reported_status"],
                    "normalized_status": run["normalized_status"],
                    "return_code": run["return_code"],
                    "timed_out": run["timed_out"],
                    "elapsed_seconds": run["elapsed_seconds"],
                    "peak_rss_bytes_sampled": run["peak_rss_bytes_sampled"],
                    "artifact_hashes": run["artifact_hashes"],
                }
                for engine, run in result["runs"].items()
            },
        }
        _emit(summary, args.json)
    elif args.command == "research-campaign":
        result = run_research_campaign(
            tuple(args.vertices), args.output_dir,
            dfs_node_limit=args.dfs_node_limit,
            sat_conflict_budget=args.sat_conflict_budget,
            smt_timeout_ms=args.smt_timeout_ms,
            wall_timeout_seconds=args.wall_timeout_seconds,
            resume=args.resume,
            drat_trim_checker=args.drat_trim_checker,
            carcara_checker=args.carcara_checker,
            proof_timeout_seconds=args.proof_timeout_seconds,
        )
        summary = {
            "status": result["status"],
            "manifest_path": result["manifest_path"],
            "completed": result["completed"],
            "errors": result["errors"],
        }
        _emit(summary, args.json)
        if result["status"] != "complete":
            sys.exit(3)
    elif args.command == "solve-smt2-cvc5":
        if args.timeout_ms < 0:
            parser.error("timeout-ms must be non-negative")
        result = run_cvc5_smt2(args.smt2, args.output_dir, timeout_ms=args.timeout_ms)
        _emit(result, args.json)
        if result["status"] == "unknown":
            sys.exit(3)
    elif args.command == "solve-cvc5":
        if args.vertices < 0 or args.timeout_ms < 0:
            parser.error("vertices and timeout-ms must be non-negative")
        result = run_cvc5(args.vertices, args.output_dir, timeout_ms=args.timeout_ms)
        _emit(result, args.json)
        if result["status"] == "unknown":
            sys.exit(3)
    elif args.command == "solve-smt":
        if args.vertices < 0 or args.timeout_ms < 0:
            parser.error("vertices and timeout-ms must be non-negative")
        result = run_z3(args.vertices, args.output_dir, timeout_ms=args.timeout_ms)
        _emit({field: getattr(result, field) for field in result.__dataclass_fields__}, args.json)
    elif args.command == "encode-sat":
        if args.vertices < 0:
            parser.error("vertices must be non-negative")
        if args.format == "dimacs":
            formula = build_r55_cnf(args.vertices)
            details = {"format": "dimacs", "vertices": args.vertices,
                       "variables": formula.variable_count, "clauses": formula.clause_count}
        else:
            variables = args.vertices * (args.vertices - 1) // 2
            clauses = 2 * (args.vertices * (args.vertices - 1) * (args.vertices - 2)
                           * (args.vertices - 3) * (args.vertices - 4) // 120) if args.vertices >= 5 else 0
            details = {"format": "smt2", "vertices": args.vertices,
                       "variables": variables, "clauses": clauses}
        if args.output:
            with Path(args.output).open("w", encoding="utf-8", newline="\\n") as stream:
                if args.format == "dimacs":
                    write_dimacs(formula, stream)
                else:
                    write_smt2(args.vertices, stream)
            details["output"] = args.output
        elif not args.json:
            if args.format == "dimacs":
                write_dimacs(formula, sys.stdout)
            else:
                write_smt2(args.vertices, sys.stdout)
        if args.json:
            print(json.dumps(details, indent=2))
    elif args.command in {"verify", "inspect"}:
        graph = import_certificate(args.graph)
        if args.command == "verify":
            result = verify_graph(graph)
        else:
            result = {"vertices": graph.n, "edges": graph.edge_count,
                      "graph_sha256": graph.digest()}
        _emit(result if args.json else json.dumps(result, indent=2), args.json)
        if args.command == "verify" and not result["valid"]:
            sys.exit(2)
    elif args.command == "decision-report":
        payload = json.loads(Path(args.results).read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
            raise ValueError("results file must be a JSON object with a results array")
        report = build_decision_report(payload["results"])
        _emit(report if args.json else json.dumps(report, indent=2), args.json)
    elif args.command == "verify-catalog":
        raw = Path(args.graph6_file).read_bytes()
        graphs = decode_graph6_catalog(raw)
        failures = []
        for index, graph in enumerate(graphs):
            result = verify_graph(graph)
            if not result["valid"]:
                failures.append({"record": index + 1,
                                 "monochromatic_k5": result["monochromatic_k5"]})
        result = {
            "records": len(graphs),
            "complement_closure_count": 2 * len(graphs),
            "source_file_sha256": hashlib.sha256(raw).hexdigest(),
            "all_records_valid": not failures,
            "failures": failures,
            "scope_note": "Checks the supplied records and their complements by color duality; "
                          "does not establish catalog completeness.",
        }
        _emit(result if args.json else json.dumps(result, indent=2), args.json)
        if failures:
            sys.exit(2)
    elif args.command == "benchmark":
        graph = Graph.from_edges(5, combinations_for_complete_graph(5))
        result = {"vertices": graph.n, "edges": graph.edge_count,
                  "verification": verify_graph(graph),
                  "native_extension_available": native_available(),
                  "note": "Single deterministic smoke benchmark; not a performance claim."}
        _emit(result if args.json else json.dumps(result, indent=2), args.json)
    elif args.command == "generate-random":
        if args.vertices < 0 or not 0 <= args.probability <= 1:
            parser.error("vertices must be non-negative and probability in [0, 1]")
        rng = random.Random(args.seed)
        edges = [(u, v) for u in range(args.vertices) for v in range(u + 1, args.vertices)
                 if rng.random() < args.probability]
        graph = Graph.from_edges(args.vertices, edges)
        export_certificate(graph, Path(args.output),
                           {"name": "erdos-renyi(g(n,p))", "seed": args.seed,
                            "probability": args.probability})
        _emit({"output": args.output, "vertices": graph.n, "edges": graph.edge_count,
               "graph_sha256": graph.digest()}, args.json)
    elif args.command == "search":
        if args.vertices < 0 or args.node_limit < 1:
            parser.error("vertices must be non-negative and node-limit must be positive")
        symmetry_breaking = not args.no_symmetry_breaking
        result = search_r55_candidate(
            args.vertices, node_limit=args.node_limit,
            symmetry_breaking=symmetry_breaking,
        )
        output: dict[str, Any] = {
            "status": result.status,
            "vertices": args.vertices,
            "decision_nodes": result.decision_nodes,
            "pruned_branches": result.pruned_branches,
            "symmetry_breaking": result.symmetry_breaking,
            "certificate": None,
        }
        if result.graph is not None:
            verification = verify_graph(result.graph)
            if not verification["valid"]:
                raise RuntimeError("internal search candidate failed independent verification")
            export_certificate(
                result.graph, Path(args.output),
                {"name": "rre-exact-backtracking-v1",
                 "node_limit": args.node_limit,
                 "symmetry_breaking": symmetry_breaking,
                 "decision_nodes": result.decision_nodes,
                 "pruned_branches": result.pruned_branches,
                 "status": result.status},
            )
            output["certificate"] = args.output
            output["graph_sha256"] = result.graph.digest()
            output["verification"] = verification
        _emit(output, args.json)
        if result.status == "budget_exhausted":
            sys.exit(3)
        if result.status == "exhausted":
            sys.exit(2)
    elif args.command == "search-native":
        if args.vertices < 0 or args.node_limit < 1:
            parser.error("vertices must be non-negative and node-limit must be positive")
        from .native import search_r55_candidate_native
        symmetry_breaking = not args.no_symmetry_breaking
        result = search_r55_candidate_native(
            args.vertices, node_limit=args.node_limit,
            symmetry_breaking=symmetry_breaking,
        )
        output = {
            "status": result["status"], "vertices": args.vertices,
            "decision_nodes": result["decision_nodes"],
            "pruned_branches": result["pruned_branches"],
            "symmetry_breaking": result["symmetry_breaking"],
            "certificate": None,
        }
        if result["status"] == "found":
            red_edges = cast(list[tuple[int, int]], result["red_edges"])
            graph = Graph.from_edges(args.vertices, red_edges)
            verification = verify_graph(graph)
            if not verification["valid"]:
                raise RuntimeError("native search candidate failed independent verification")
            export_certificate(
                graph, Path(args.output),
                {"name": "rre-cpp20-bitboard-dfs-v1",
                 "node_limit": args.node_limit,
                 "symmetry_breaking": symmetry_breaking,
                 "decision_nodes": result["decision_nodes"],
                 "pruned_branches": result["pruned_branches"],
                 "status": result["status"]},
            )
            output["certificate"] = args.output
            output["graph_sha256"] = graph.digest()
            output["verification"] = verification
        _emit(output, args.json)
        if result["status"] == "budget_exhausted":
            sys.exit(3)
        if result["status"] == "exhausted":
            sys.exit(2)
    elif args.command == "parallel-search":
        if args.vertices < 0 or args.prefix_depth < 0 or args.prefix_depth > 16:
            parser.error("vertices must be non-negative and prefix-depth in [0, 16]")
        if args.workers is not None and args.workers < 1:
            parser.error("workers must be positive")
        if args.node_limit_per_task < 1:
            parser.error("node-limit-per-task must be positive")
        result = parallel_search_r55_candidate(
            args.vertices, workers=args.workers, prefix_depth=args.prefix_depth,
            node_limit_per_task=args.node_limit_per_task,
            symmetry_breaking=not args.no_symmetry_breaking,
            checkpoint_path=args.checkpoint, resume=args.resume,
        )
        output = {key: value for key, value in result.items() if key != "candidate_edges"}
        if result["candidate_edges"] is not None:
            graph = Graph.from_edges(args.vertices, result["candidate_edges"])
            verification = verify_graph(graph)
            if not verification["valid"]:
                raise RuntimeError("parallel candidate failed independent verification")
            export_certificate(
                graph, Path(args.output),
                {"name": "rre-parallel-prefix-search-v1",
                 "workers": args.workers, "prefix_depth": result["prefix_depth"],
                 "node_limit_per_task": args.node_limit_per_task,
                 "symmetry_breaking": result["symmetry_breaking"],
                 "task_count": result["task_count"],
                 "decision_nodes": result["decision_nodes"]},
            )
            output["certificate"] = args.output
            output["verification"] = verification
        else:
            output["certificate"] = None
        _emit(output, args.json)
        if result["status"] == "budget_exhausted":
            sys.exit(3)
        if result["status"] == "exhausted":
            sys.exit(2)


def combinations_for_complete_graph(n: int) -> list[tuple[int, int]]:
    return [(u, v) for u in range(n) for v in range(u + 1, n)]


if __name__ == "__main__":
    main()
