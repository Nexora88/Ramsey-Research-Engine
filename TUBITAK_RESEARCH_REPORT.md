# TÜBİTAK 2204-A Research Report — Working Draft

**Project title:** Ramsey Research Engine: Yapısal Grafik Aileleriyle R(5,5) Araştırması ve Doğrulanabilir Hesaplamalı Kanıt Altyapısı  
**Researcher:** Ahmet Eymen Bakraç  
**Competition:** TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması  
**Field alignment:** Mathematics — Graph Theory / Combinatorics  
**Project team:** Individual project; one student only  
**Student researcher and project owner:** Ahmet Eymen Bakraç  
**Status:** Working draft, not a final submission

> **Scientific integrity:** This project has not solved R(5,5). No verified K43 witness is claimed. Verified finite checks, software engineering, provisional observations, and open tasks are distinguished below.

## Abstract
This project develops the Ramsey Research Engine (RRE), a reproducible computational platform for investigating the classical two-colour Ramsey number R(5,5). A red/blue edge-colouring is represented by a simple graph G and its complement: red monochromatic K5s are cliques in G and blue monochromatic K5s are cliques in the complement. The research objective is not to repeat unstructured random SAT runs, but to generate mathematically structured candidate families, reduce them using justified graph invariants and symmetry, and test finite instances with exact independent validation and proof-aware solvers.

RRE includes exact K5 checking, strict graph input, provenance and SHA-256 manifests, a pinned 328-record published 42-vertex reference dataset, and reproducible experiment protocols. An implemented excess identity was audited on all 33,867 labelled simple graphs through order 6, with no counterexample in that finite domain. A paired fixed-core extension campaign processed all 328 supplied McKay 42-vertex records in both the baseline and strengthened encodings: each arm recorded 328 UNSAT outcomes, zero SAT outcomes, and zero inconclusive outcomes, with per-core DRAT-trim proof checking reported as successful. An independent rebuild and fresh proof audit also completed successfully. This is a restricted result: it excludes one-vertex extensions of those exact 328 supplied cores under the encoded conditions; it does not prove that the catalogue is complete or that no K43 graph exists. The inside-out seed and bounded edge-switch campaign exposed an unresolved K24 graph6 decoding error. RRE currently makes no claim to have solved R(5,5), and no verified K43 witness is recorded.

## 1. Problem statement
R(5,5) is the least n such that every red/blue colouring of the edges of K_n contains a monochromatic K5. Equivalently, a graph G is a valid order-n lower-bound witness when neither G nor its complement contains K5. The project baseline is 43 ≤ R(5,5) ≤ 46; the exact value remains unresolved by this project.

## 2. Aim and research question
**Aim:** Develop a reproducible, mathematically structured computational method to investigate whether a valid 43-vertex two-colouring exists.

**Research question:** Can degree sequences, neighbourhood intersections, common K4 structure, automorphism orbits, induced-subgraph structure, and invariant-preserving transformations create a better-justified candidate search space than broad unstructured brute force?

## 3. Hypothesis
A structure-guided search may concentrate computation on candidate families with better mathematical justification than repeated random solver runs. This is a hypothesis, not a theorem. Compare against baselines under identical inputs and budgets. A smaller formula alone does not establish broader coverage or a mathematical result.

## 4. Related work
The project uses published Ramsey graph data attributed to Brendan D. McKay, including a 328-record 42-vertex reference file. The source warns that the list may not be complete. Exoo constructions are treated as published reference inputs. Ge et al. (2022) Example 6.2 is undergoing independent finite-count audit. Angeltveit and McKay's 2026 upper-bound paper is a target for staged reproducibility; the project's small-order excess-identity audit does not reproduce its LP and gluing proof.

See RELATED_WORK_AND_GAPS.md for source links, licensing, and open questions. Verify complete bibliographic metadata from primary sources before submission.

## 5. Original work and method
RRE work includes exact red/blue K5 validation; dataset identity and provenance; deterministic induced-subgraph seed generation; bounded alternating-cycle edge-colour switches; proof-aware SAT repair with fixed-edge substitutions; experiment records and duplicate-run prevention; and independent proof/witness checking. The final report must state the student's actual role in designing, implementing, testing, and interpreting each component. External datasets, published algorithms, solvers, and proof checkers must be acknowledged.

## 6. Procedure
1. Validate source graphs and record hashes/provenance.
2. Generate candidates from a documented mathematical family.
3. Check invariants and exact K5-freeness before expensive solver work.
4. Canonicalize and deduplicate with tool/version/output recorded.
5. Build SAT/SMT formulas from an explicit mathematical encoding.
6. Record formula hash, solver version, budgets, exit code, and resource use.
7. For SAT, reconstruct the complete graph and validate independently.
8. For UNSAT, require an independently checked proof tied to exact formula bytes.
9. Preserve UNKNOWN, timeout, and failed validation without converting them into mathematical conclusions.

## 7. Results and current evidence
- The McKay reference file contains 328 order-42 records and has pinned byte identity. RRE checks the supplied records; this does not prove catalogue completeness.
- The excess-identity audit covered 33,867 labelled simple graphs of orders 1–6 and found no counterexample in that finite domain. It does not verify the full 2026 paper proof.
- PR #77 merged the inside-out K22/K24/K26 seed and bounded switch tooling. K22 and K26 jobs completed; K24 encountered a graph6 truncation error and must be fixed before its results are accepted.
- **328-core paired extension campaign:** the baseline and strengthened arms each processed 328/328 supplied McKay cores and recorded 328 UNSAT, 0 SAT, and 0 inconclusive results; the per-core DRAT-trim checks were reported accepted. An independent rebuild and fresh DRAT-trim audit also passed. This proves only that the specified one-vertex extension formulas for these exact supplied cores are UNSAT. It is not a complete K43 nonexistence proof.
- PR #90's graph6 diagnostic and source-count audit merged. It verified representative nauty/Traces interoperability and synthetic truncation diagnostics; it did not reproduce the historical malformed K24 producer record or recount the complete published 352,366-graph dataset. The K24 root cause remains open.
- PR #76's Ge et al. Example 6.2 bitset audit and PR #70's compact Exoo repair-CNF work remain open in the latest repository status inspected for this draft; their findings must not be presented as merged/final results.
- A new order-43 research workflow is still running at the time of this update. Its final solver status and proof artifacts must be inspected before this report is frozen.

Detailed records and artifact IDs are in EXPERIMENT_LEDGER.md; proof scope is in PROOF_STATUS.md.

## 8. Discussion
Search scale is not equivalent to mathematical progress. UNKNOWN is not evidence of nonexistence; a successful workflow is not a theorem; and a finite catalogue is not complete unless completeness is proved. The next stage prioritizes new structurally defined graph families, exact reduction arguments, and proof-producing experiments over repeated random SAT attempts.

## 9. Limitations
No verified K43 witness has been obtained in the evidence summarized here. The McKay 328-record catalogue is not known complete. K24 graph6 failure remains unresolved. Order-43 to order-45 campaigns recorded UNKNOWN. The full computational proof in the cited 2026 upper-bound paper has not been reproduced. The Ge et al. Example 6.2 discrepancy remains provisional.

## 10. Planned work
1. Inspect the currently running order-43 workflow to terminal status and independently audit any SAT model or UNSAT proof before reporting it.
2. Continue beyond the 328 supplied McKay cores by investigating catalogue completeness and structurally generated 42-vertex cores.
3. Diagnose the K24 raw graph6 producer output; do not pad or silently repair malformed records.
4. Complete review of PR #76 and PR #70 and classify their results only after CI and artifact inspection.
5. Develop structurally constrained K43 candidate families and compare against baselines under controlled budgets.
6. Reproduce tractable LP/certificate components of the 2026 paper independently.
7. Freeze a tagged source archive, final report, poster, and oral-presentation materials only after evidence is stable.

## 11. Ethics and reproducibility
Attribute all external data and publications; record licences; hash source inputs, formulas, certificates, solver outputs, and proofs; retain failed experiments; never claim a result from unverified solver status. Archive code, environment instructions, tests, and manifests with a tagged release.

## 12. References to complete
- Brendan D. McKay, Combinatorial Data, Ramsey graph data: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
- Angeltveit and McKay, “R(5,5) ≤ 46”, Journal of Graph Theory 112(3), 198–208 (2026), DOI: https://doi.org/10.1002/jgt.70029
- Ge et al. (2022), Example 6.2: insert complete publisher-verified citation and DOI.
- Exoo construction source(s): insert exact publication details for every graph used.

## 13. TÜBİTAK 2204-A completion checklist
- [x] Confirm the 2026–2027 2204-A call: application deadline 4 January 2027, 17:30 (Türkiye time); application is through TYBS.
- [ ] Confirm current official 2204-A guide, report template, format/page limits, and required preliminary application fields.
- [ ] Add school, grade, province/region, advisor, and required forms.
- [ ] State the student's exact contribution and project timeline; do not invent roles or dates.
- [ ] Replace provisional status with final workflow and artifact outcomes.
- [ ] Complete references, citations, and access dates.
- [ ] Add diagrams for graph encoding and research pipeline.
- [ ] Attach reproducibility instructions and selected manifests/certificates.
- [ ] Check originality, privacy, data licences, and competition rules.
- [ ] Obtain advisor or independent graph-theorist review of mathematical claims.

---
**Draft owner:** Ahmet Eymen Bakraç  
**Document status:** Working draft updated 2026-12-13; not submission-ready until current official guide/template requirements, final workflow outcomes, bibliography, student timeline, and school/advisor fields are verified.
