# Publication Readiness — Ramsey Research Engine

**Reviewed snapshot:** 29 December 2026; see [dated research snapshot](../docs/RESEARCH_STATUS_2026-12-29.md)  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Manuscript:** [RRE computational framework](RRE_COMPUTATIONAL_FRAMEWORK.md)  
**Status:** working draft; not peer reviewed; no DOI claimed.

## Publication track A — software and methods paper

The defensible contribution is an auditable open-source workflow for exact two-colour graph validation, structured candidate generation, fixed-core SAT encodings, proof checking, native/reference implementation comparisons, and content-addressed computational records.

The manuscript is **not** a paper claiming a new value or bound for R(5,5). Maintain the distinctions between:
- a SAT model and a reconstructed, independently checked graph witness;
- solver UNSAT and an independently checked proof for the exact formula;
- a fixed-core or restricted-family exclusion and a complete classification;
- bounded search, UNKNOWN, timeout, or cancellation and exhaustive nonexistence;
- a successful workflow and a mathematical theorem.

PR #98 (paper preparation) and PR #96 (non-Exoo structured candidate families and evidence workflow) are merged in the reviewed snapshot. The manuscript now records the PR #96 outcomes with their restricted scope; it must not continue to describe #96 as open or excluded.

## Publication track B — mathematical result paper

A separate theorem/result paper is not ready. Open it only when a genuinely new result has a complete mathematical statement, formal reduction, raw data and source provenance, independent verification, and external expert review. A verified K43 witness would establish R(5,5) ≥ 44, not the exact value by itself. A restricted-family UNSAT proof must remain labelled as restricted.

The Ge et al. Example 6.2 count discrepancy remains a provisional example-level reproducibility observation (the RRE implementations record 1 red and 11 blue K5s for the literal construction, compared with 1 red and 8 blue stated in the example). It is not an erratum or refutation; obtain independent external review and author feedback before stronger language.

## Evidence currently suitable for cautious reporting

- 328 supplied order-42 McKay representatives: 328 fixed-core extension formulas reported UNSAT; 328 DRAT-trim proofs accepted. Scope is only the supplied representatives; catalogue completeness is not established.
- Python/C++20 bounded parity: eight one-million-node configurations matched exactly; all exhausted the configured budget.
- Unrestricted order-43 multi-engine campaign: Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5 all inconclusive; no witness or proof.
- PR #96 repair ledger: six candidate-specific neighbourhoods UNSAT with checked proofs, two UNKNOWN, four not attempted; these are local exclusions only.
- PR #96 structured families: three-block K43 and K44 outcomes UNKNOWN; the relaxed two-block K44 UNSAT proof excludes only the exact encoded family.
- Near-circulant perturbations and broader two-block families remain future research directions. The local circulant census is not promoted as a permanent publication result until its raw archive, source revision, and independent checking package are included in a versioned release.

## Mandatory pre-submission gates

- [ ] Freeze a final source commit and manuscript version; record both in the paper.
- [ ] Audit every numerical table against immutable raw artifacts and manifests.
- [ ] Verify all graph, formula, proof, and archive hashes independently.
- [ ] Preserve raw inputs, formulas, proofs, logs, tool versions, scripts, and failed/UNKNOWN outcomes.
- [ ] Ensure the evidence release contains the exact artifact IDs listed in the PR #96 evidence ledger and the earlier fixed-core/benchmark reports.
- [ ] Publish a versioned GitHub Release with unchanged evidence packages.
- [ ] Connect the GitHub repository to Zenodo and verify the archived release.
- [ ] Cite the DOI only after Zenodo has minted it and the DOI resolves to the exact release.
- [ ] Obtain an independent technical read of the fixed-core encoding and proof scope.
- [ ] Obtain independent review of the Ge Example 6.2 discrepancy before describing it as an error.
- [ ] Select a journal/proceedings venue that fits computational graph theory and research software.
- [ ] Follow venue rules for authorship, AI-use disclosure, software citation, and data availability.

## Zenodo and release readiness

The repository contains .zenodo.json and CITATION.cff, and the repository is already enabled in Zenodo's GitHub integration. No version-specific DOI has yet been verified; do not assert one until Zenodo ingests a reviewed GitHub Release and the record is checked. The PR #96 evidence ledger records temporary Actions artifact IDs and expiry dates. The manual-only immutable-release workflow is wired to run both the original evidence archiver and the PR #96 archiver, combine their indexes and checksums, and publish the validated ZIP packages. The workflow has deliberately not been dispatched during this documentation phase; a successful permanent release/deposit has not yet been verified.

The next archive operation must download the exact listed artifacts, compare GitHub API digests and ZIP SHA-256 values, validate embedded manifests/proofs, and publish the unchanged evidence. Do not launch research workflows or tests as part of this preparation step.

## Academic outreach

Request criticism and technical review, not endorsement or publicity. The repository contains a collaboration brief and draft correspondence files. Keep all outreach as drafts; do not send messages. Share the manuscript and permanent evidence package only after the DOI exists.

Priority expert-review topics:
1. Radziszowski: survey placement, historical bounds, and the precise status of the order-42 catalogue.
2. Angeltveit/McKay or other computational graph theorists: fixed-core encoding, proof scope, and reproducibility.
3. Ge et al.: neutral clarification of the Example 6.2 finite count discrepancy, without alleging a theorem error.

## Venue assessment

- **Journal of Open Source Software (JOSS):** plausible first venue for a software paper, subject to a candid eligibility check. The paper must explain the research need, software design, research use, installation, testing, and community contribution. The project must not imply that the current draft is already accepted or eligible.
- **Journal of Graph Theory:** not the first target for a software-only paper; reconsider only if a substantial new theoretical or structural result is established.
- **Experimental Mathematics:** a possible future home for a mathematical result supported by computation; the present manuscript does not claim a new theorem.

References:
- JOSS scope: https://joss.theoj.org/about
- JOSS submission requirements: https://joss.readthedocs.io/en/latest/submitting.html
- Journal of Graph Theory: https://onlinelibrary.wiley.com/page/journal/10970118/homepage/productinformation.html
- Experimental Mathematics: https://www.tandfonline.com/journals/uexm20


## Current publication gate — 29 December 2026

The latest dated research snapshot is [RESEARCH_STATUS_2026-12-29.md](../docs/RESEARCH_STATUS_2026-12-29.md). It records the 13,776-attempt K42 switch-family negative result with artifact and manifest digests, and explicitly states the limits of that result. The unrestricted K43 Cube-and-Conquer campaign remains incomplete; no global K43 exclusion or new Ramsey bound is claimed. The publication manuscript must not imply otherwise.

The main-branch documentation update is not a scientific release, peer review, or proof validation. Keep the software/methods paper and any future mathematical-result paper separate. A public preprint should include the exact frozen commit and permanent evidence archive, not temporary Actions artifact links alone.
