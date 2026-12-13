# TÜBİTAK 2204-A Research Report — Working Draft

**Project title:** R(5,5) Ramsey Sayısının Yapısal Çizge Arama Yöntemleriyle İncelenmesi  
**Researcher:** Ahmet Eymen Bakraç  
**Competition:** TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması  
**Field alignment:** Mathematics — Graph Theory / Combinatorics  
**Project team:** Individual project; one student only  
**Student researcher and project owner:** Ahmet Eymen Bakraç  
**Status:** Working draft, not a final submission; evidence status updated 2026-12-13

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
The project uses published Ramsey graph data attributed to Brendan D. McKay, including a 328-record 42-vertex reference file. The source warns that the list may not be complete. Exoo constructions are treated as published reference inputs. Ge et al. (2022) Example 6.2 has been checked by two different RRE implementations (colour-matrix enumeration and adjacency-bitset enumeration). Both report 1 red and 11 blue K5s for the encoded Example 6.2 variant, whereas the paper is reported to state 8 blue K5s. This remains a finite-example discrepancy pending a persisted raw certificate, independent external reproduction, and author/expert review; it is not evidence that the paper's main theorem is false. Angeltveit and McKay's 2026 upper-bound paper remains only partially audited: the excess identity was tested on 33,867 labelled graphs through order 6. A new exact-rational reproduction verifies the four local degree-class excess minima in Section 4, and a separate toy pointed-graph example enumerates 16 cross-edge completions and rejects one K5-containing completion. These are local/illustrative reproductions, not the full LP, graph catalogues, or production gluing proof.

See RELATED_WORK_AND_GAPS.md for source links, licensing, and open questions. Verify complete bibliographic metadata from primary sources before submission.

## 5. Original work and method
RRE work includes exact red/blue K5 validation; dataset identity and provenance; deterministic induced-subgraph seed generation; bounded alternating-cycle edge-colour switches; proof-aware SAT repair with fixed-edge substitutions; experiment records and duplicate-run prevention; and independent proof/witness checking. The student directed the research question, mathematical search strategy, prioritisation of candidate families, and experiment requirements. AI-assisted tools were used to draft, modify, and debug code and documentation; therefore generated code is not represented as solely hand-written by the student. The student remains responsible for understanding, explaining, testing, and accurately interpreting every submitted component. The final contribution statement must distinguish student decisions from AI-assisted implementation and third-party software. External datasets, published algorithms, solvers, and proof checkers must be acknowledged.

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
- **Ge et al. Example 6.2 (PR #76):** the independent bitset implementation and its regression tests passed the recorded CI run. It examined all 962,598 five-vertex subsets and reproduced 1 red / 11 blue K5s, including the two additional blue tuples recorded by the test. PR #76's dedicated raw-certificate workflow passed and uploaded artifact 16667788349 (548 bytes; archive SHA-256 5664a2f7ff4648cf1012afdc659388f34812fa3b2ec6d575429ab26affe82623). The result JSON SHA-256 is ad5ff1382a664b309767d74a695bc2e621b13644ca28137d9267a6f51be5ff02; its Example 6.2 result-payload hash is 92caa3099cd04e12eddb8bad2ecbea066b2de746e14c772fa8bec691ec387198. The certificate records the 962,598-subset exhaustive count and the two extra blue tuples. PR #76 is still undergoing its full branch checks; no external graph theorist or original author has yet independently reviewed the discrepancy.
- **K43 order-43 campaign:** run 48993014895 completed and uploaded artifact 16629938940 (64,992,844 bytes; archive SHA-256 34dbd0b1f81e7a6aa6fb51b5de6dda7b4d09ff7616545a474247fc2bb4f2b6da). The solver manifests report UNKNOWN/timeouts and no verified SAT witness or proof-backed UNSAT result. This is an inconclusive search, not a nonexistence result.
- **Multi-candidate repair:** PR #76's multi-candidate run completed. The recorded campaign summary was 12 unique candidates, 8 repair attempts, 6 proof-checked UNSAT neighbourhoods, 2 UNKNOWN attempts, and 4 budget-skipped cases. These outcomes exclude only the exact encoded local repair neighbourhoods; they do not eliminate all K43 candidates. Previously checked neighbourhoods must not be rerun without a changed formula or a new mathematical reason.
- **Cube-and-Conquer / LRAT (PR #84):** after the workflow dependency fixes, the real-tool smoke job passed. Its uploaded artifact 16667860699 (6,668 bytes; SHA-256 70460fbee49869918428fdc49a7074ceb49207455aa888ed31953a7c783d32f1) verifies a deliberately tiny 3-variable, 8-clause fixture: one exhaustive cube, CaDiCaL/Kissat UNSAT, DRAT-to-LRAT conversion, and CakeLPR acceptance. This establishes the prototype plumbing on a toy fixture only, not K43-scale proof capability. The current PR #84 K43 campaign and hitting-set workflows were still pending at the latest inspection.
- **McKay fixed-core extension:** the full paired campaign processed all 328 supplied cores in both baseline and strengthened encodings; each arm recorded 328 UNSAT, 0 SAT, 0 inconclusive, and 328 DRAT-trim-accepted proofs. Independent rebuild and fresh DRAT-trim audit matched all 328 CNFs and accepted all 328 proofs. The 3,465,611-byte archive for run 49092036977 has SHA-256 cdba1a6b81512b3343525980b6481b98aaf3b9849bafe7c9ef5d0241284b7787. This excludes only one-vertex extensions of the exact 328 supplied cores under those encodings.
- **K42 oriented inventory:** a separate check produced 656 oriented records by pairing each of the 328 supplied graphs with its colour-complement. All source and complement records passed graph6 round-trip and independent/RRE verification. The public Ramsey Graph Repository also lists 656 order-42 (5,5)-graphs; however, RRE has not yet established one-to-one isomorphism-class correspondence with that listing. A matching count is not a completeness proof.

Detailed records and artifact IDs are in EXPERIMENT_LEDGER.md; proof scope is in PROOF_STATUS.md.

## 8. Discussion
Search scale is not equivalent to mathematical progress. UNKNOWN is not evidence of nonexistence; a successful workflow is not a theorem; and a finite catalogue is not complete unless completeness is proved. The next stage prioritizes new structurally defined graph families, exact reduction arguments, and proof-producing experiments over repeated random SAT attempts.

## 9. Limitations
No verified K43 witness has been obtained in the evidence summarized here. The McKay 328-record catalogue is not known complete. K24 graph6 failure remains unresolved. Order-43 campaigns recorded UNKNOWN and no verified K43 witness. The 328-core extension result is catalog-limited. The full computational proof in the cited 2026 upper-bound paper has not been reproduced. The Ge et al. Example 6.2 discrepancy remains provisional pending raw certificate publication and external review.

## 10. Planned work
1. Finish PR #76's raw bitset-certificate workflow; compare its exact input and tuple list with the first implementation, then seek an independent graph-theory review and contact the paper's authors neutrally.
2. Let the current PR #84 K43 workflows reach terminal status; inspect every artifact and never rerun previously eliminated repair neighbourhoods without a changed formula or new justification.
3. Investigate K42 catalogue coverage mathematically: define the full set of K5-free 42-vertex colourings, specify canonicalisation under vertex permutations and colour swap, and determine whether an exhaustive generator or a provable structural reduction can cover all isomorphism classes beyond the 328 supplied records.
4. Diagnose the K24 raw graph6 producer output; do not pad or silently repair malformed records.
5. Extend the newly added exact-rational local excess-bound and toy pointed-graph gluing reproduction to a paper-data-backed subproblem; do not describe the toy fixture as reproducing the full LP or theorem.
6. Freeze a tagged source archive, immutable experiment ledger, final report, poster, and oral-presentation materials only after evidence is stable.

## 11. Ethics, AI assistance, and reproducibility
The student selected and directed the research question, mathematical strategy, experiment priorities, and evidence requirements. AI-assisted tools were used as a development assistant for code drafting, implementation changes, debugging, and documentation. The project does not claim that all code was independently hand-written by the student. Before submission, the student must be able to explain the mathematical model, algorithms, source files, test logic, solver encodings, and limitations, and must personally review the claims and evidence. AI assistance and all third-party software/data must be disclosed and attributed according to the current competition rules. Record licences; hash source inputs, formulas, certificates, solver outputs, and proofs; retain failed experiments; never claim a result from unverified solver status. Archive code, environment instructions, tests, and manifests with a tagged release.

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
