"""Translate verified order-level results into rigorous Ramsey bounds."""
from __future__ import annotations

from typing import Any

# The repository's established baseline: a verified K42 colouring and the
# published upper bound R(5,5) <= 46.
BASE_LOWER_BOUND = 43
BASE_UPPER_BOUND = 46
_ALLOWED_STATUSES = {"sat", "unsat", "unknown", "budget_exhausted", "timeout", "error"}


def build_decision_report(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute only implications supported by independently verified evidence.

    A SAT row needs certificate_verified=True and yields R >= order + 1.
    An UNSAT row needs proof_verified=True and yields R <= order.
    Solver statuses without the matching independent verification remain
    inconclusive. Contradictory verified evidence raises ValueError.
    """
    if not isinstance(results, list):
        raise TypeError("results must be a list of result objects")

    lower = BASE_LOWER_BOUND
    upper = BASE_UPPER_BOUND
    rows: list[dict[str, Any]] = []

    for index, item in enumerate(results):
        if not isinstance(item, dict):
            raise TypeError(f"results[{index}] must be an object")
        order = item.get("order")
        status = item.get("status")
        if type(order) is not int or order < 5:
            raise ValueError(f"results[{index}].order must be an integer >= 5")
        if status not in _ALLOWED_STATUSES:
            raise ValueError(f"results[{index}].status is not a supported status")

        evidence: str
        implication: str | None = None
        if status == "sat":
            if item.get("certificate_verified") is True:
                lower = max(lower, order + 1)
                evidence = "verified_sat_witness"
                implication = f"R(5,5) >= {order + 1}"
            else:
                evidence = "sat_without_verified_graph_certificate"
        elif status == "unsat":
            if item.get("proof_verified") is True:
                upper = min(upper, order)
                evidence = "independently_verified_unsat_proof"
                implication = f"R(5,5) <= {order}"
            else:
                evidence = "unsat_without_independent_proof"
        else:
            evidence = "inconclusive_solver_or_resource_result"

        rows.append({
            "order": order,
            "solver_status": status,
            "evidence_class": evidence,
            "implication": implication,
            "run_id": item.get("run_id"),
            "formula_sha256": item.get("formula_sha256"),
            "certificate_sha256": item.get("certificate_sha256"),
            "proof_sha256": item.get("proof_sha256"),
        })

    if lower > upper:
        raise ValueError(
            "contradictory verified evidence: lower bound exceeds upper bound; "
            "audit formulas, color convention, certificates, proofs and provenance"
        )

    exact = lower if lower == upper else None
    return {
        "schema": "rre.r55-mathematical-decision-report/v1",
        "known_baseline": {
            "lower_bound": BASE_LOWER_BOUND,
            "upper_bound": BASE_UPPER_BOUND,
            "note": "Baseline is not re-proved by this report; see repository provenance and proof records.",
        },
        "verified_bounds": {"lower_bound": lower, "upper_bound": upper},
        "exact_value": exact,
        "decision": (
            f"R(5,5) = {exact}" if exact is not None
            else f"Current certified interval: {lower} <= R(5,5) <= {upper}"
        ),
        "results": rows,
        "rules": {
            "sat": "A verified K_n witness proves R(5,5) >= n+1.",
            "unsat": "A complete independently checked UNSAT proof for K_n proves R(5,5) <= n.",
            "inconclusive": "UNKNOWN, timeout, budget exhaustion, missing certificate or missing proof changes no bound.",
            "catalog": "A no-match against the supplied 328-core catalog is not a completeness proof.",
        },
    }
