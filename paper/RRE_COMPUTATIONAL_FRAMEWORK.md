# Ramsey Research Engine: A Reproducible Computational Framework for Investigating R(5,5)

**Author:** Ahmet Eymen Bakraç  
**Affiliation:** Independent researcher  
**Manuscript status:** Working preprint draft; not peer reviewed  
**Software:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Software/evidence basis:** source snapshot 8153a87e5b5f7dc268a2c021fa0cd8fe6223e5e0, immediately after PRs #98 and #96 were merged on 23 December 2026. Subsequent commits in main during this preparation phase modify publication documentation and the manual evidence-release workflow, not the computational source used for the reported runs. The final publication snapshot must be frozen and cited in the versioned release; the manuscript remains a working draft until the raw artifacts and all numerical claims are re-audited against that release.

## Abstract

We describe the Ramsey Research Engine (RRE), an open-source computational framework for investigating the classical two-colour Ramsey number R(5,5). The software combines exact graph validation, structured candidate generation, fixed-core extension encodings, SAT/SMT integrations, native C++ search, and content-addressed experiment records. The framework is designed around a strict separation between solver outcomes and mathematical conclusions: SAT models are reconstructed and checked as graphs, while UNSAT claims require independently checked proof certificates and are restricted to the exact encoded search space.

We report three representative computational studies documented in the repository. First, a fixed-core campaign examined 328 supplied 42-vertex Ramsey graphs; all 328 one-vertex extension formulas were reported UNSAT, with all 328 proof certificates accepted by DRAT-trim. This excludes extensions of those supplied representatives, not all possible 42-vertex cores. Second, a bounded C++20 depth-first-search benchmark showed exact parity with the Python reference implementation at a one-million-node budget, with measured native throughput between approximately 86.1 and 115.1 million nodes per second in the recorded environment; all runs exhausted their budgets and found no witness. Third, an unrestricted order-43 multi-engine campaign ended inconclusively across Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5. A further structured-search evidence set is recorded in the repository: six candidate-specific K43 repair neighbourhoods have independently checked UNSAT proofs, two are UNKNOWN, and four were not attempted; a restricted two-block K44 formula also has a checked UNSAT proof. These results exclude only their exact neighbourhoods or structural families. They do not establish a new bound. The current literature interval remains 43 <= R(5,5) <= 46.

**Keywords:** Ramsey theory; graph theory; SAT; SMT; proof certificates; computational mathematics; reproducible research.

## 1. Introduction

For positive integers s,t, the classical Ramsey number R(s,t) is the least integer n such that every red/blue colouring of the edges of the complete graph K_n contains either a red K_s or a blue K_t. In the diagonal case s=t=5, the best established bounds are

\[
43 \leq R(5,5) \leq 46.
\]

The lower bound follows from a two-colouring of K_42 without a monochromatic K_5 [1]. The upper bound of 46 was established by Angeltveit and McKay using linear programming and extensive computer-assisted case checking, with the computational parts independently implemented by both authors [2]. The current dynamic survey of small Ramsey numbers provides broader context and references [3].

The gap between these bounds motivates computational investigation. A naive colouring of K_43 has binomial(43,2)=903 binary edge variables. RRE therefore investigates structured subproblems rather than treating every run as an undifferentiated brute-force search.

The contribution of this paper is a software and research-methods contribution. It documents an implementation and evidence workflow for graph validation, fixed-core SAT encoding, proof checking, performance comparison, and reproducible experiment archival. It does not claim a new Ramsey bound or a solution of R(5,5).

## 2. Mathematical formulation

Represent a red/blue colouring of K_n by a simple graph G, whose edges are red; the edges of the complement G-bar are blue. The colouring is a valid (5,5,n)-colouring exactly when neither G nor its complement contains a clique of order five.

A valid colouring on 43 vertices would establish R(5,5) >= 44. Conversely, proving that no such colouring exists would establish R(5,5) <= 43, and together with the published lower bound would determine the number. A search timeout or failure to find a colouring does neither.

### 2.1 Fixed-core extension

Let C be a fixed valid 42-vertex colouring. To extend it by a new vertex x, introduce 42 Boolean variables, one for each edge xv, v in V(C). For every red K_4 in C, add a clause requiring at least one of the four incident edges from x to that K_4 to be blue. For every blue K_4, add the symmetric clause requiring at least one new incident edge to be red. These clauses are precisely the local conditions preventing x from completing a monochromatic K_5 with a monochromatic K_4 in the fixed core.

This formula decides the one-vertex extension problem for that fixed core. It does not quantify over all possible 42-vertex cores. Colour complementation maps a core to an equivalent extension instance with all new-edge colours reversed.

## 3. Software architecture and methods

RRE is implemented primarily in Python, with optional C++20 acceleration. The repository includes:
- graph and complement representations with exact monochromatic-clique validation;
- strict graph6 parsing and JSON graph certificates;
- deterministic search and checkpoint/resume support;
- SAT and SMT solver adapters;
- fixed-core extension encodings;
- native search and local-search components;
- proof-checker integration and experiment manifests;
- automated tests and GitHub Actions workflows.

The Python implementation serves as a reference for native parity tests. Search outcomes are recorded distinctly as SAT, UNSAT, UNKNOWN, budget exhaustion, timeout, or error. A SAT model is not accepted until converted to a complete colouring and checked by the graph validator. An UNSAT result is not accepted as a proof until the exact formula and proof object are checked independently.

### 3.1 Evidence and integrity

Each experiment should preserve the source commit, input identity, formula hash, solver and checker versions, command-line parameters, random seed, platform, resource limits, wall time, result status, proof-check status, output hashes, and artifact location. This makes it possible to distinguish an experiment that completed operationally from one that resolved a mathematical question.

The Boolean SAT backend includes Glucose 4, whose clause-learning strategy is described by Audemard and Simon [9] and whose lineage builds on MiniSat [10]. The SMT integrations include Z3 [11] and cvc5 [12]. Where canonical graph labelling is used, the relevant algorithmic reference is nauty/Traces [13]. DRAT-trim is used as an external checker for supported clausal proof formats [4]. A successful proof check establishes UNSAT for the exact formula supplied to the checker; it does not establish that the formula models a larger search space than its assumptions permit.

## 4. Computational studies

The values below are taken from the repository's dated experiment reports. They are software and bounded-search measurements, not new Ramsey-number bounds.

### 4.1 The 328 fixed-core extension instances

The repository report documents 328 supplied 42-vertex representatives from the McKay data collection. Each instance uses 42 extension variables. The campaign reports:

| Quantity | Recorded value |
|---|---:|
| Supplied fixed cores | 328 |
| Extension formulas | 328 |
| Variables per formula | 42 |
| Total clauses | 758,044 |
| Clauses per formula | 2,297–2,331 |
| Mean clauses per formula | 2,311.11 |
| Solver outcomes | 328 UNSAT |
| DRAT-trim accepted proofs | 328/328 |
| Formula/proof hash mismatches | 0 |

The report also records cumulative solver time of 0.6145 seconds and cumulative DRAT-trim time of 17.3071 seconds for the measured campaign. An archived independent rerun is documented with its own artifact and hash checks [5].

**Interpretation.** Each accepted proof excludes a one-vertex extension of its corresponding supplied core. The McKay collection is a set of known representatives; its completeness for all 42-vertex Ramsey graphs is not proved. Therefore these 328 UNSAT results do not prove that no 43-vertex witness exists and do not change the known interval.

### 4.2 Python/C++20 bounded-search parity

A recorded benchmark compared Python and C++20 depth-first search at a fixed one-million-decision-node budget for orders 43–46, with symmetry breaking both enabled and disabled. The eight configurations had exact parity in the recorded status, decision count, pruning count, and witness fields. Native throughput ranged from 86,102,512 to 115,088,797 nodes per second, corresponding to reported speedups from 89.57x to 101.39x relative to Python in that environment [6].

All eight runs exhausted the configured node budget and returned no witness. These data support implementation parity and a benchmark-specific throughput comparison; they do not demonstrate exhaustive search of the full colouring space.

### 4.3 Unrestricted order-43 multi-engine campaign

A five-engine campaign ran Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5 on an order-43 encoding. All five outcomes were inconclusive: the DFS engines exhausted their configured node budgets, Glucose 4 reached its wall-time limit, and Z3 and cvc5 returned UNKNOWN. No SAT witness, DRUP proof, or Alethe proof was produced [7].

The workflow and archive completed, but the mathematical question remained undecided. This is an example of why campaign completion and solver status must be separate fields in a research record.

### 4.4 Published-construction audit

RRE includes an exhaustive enumeration of the five-vertex subsets in the construction described in Example 6.2 of Ge et al. [8]. The repository report records one red and eleven blue monochromatic K_5 subgraphs for the literal construction, whereas the example states one red and eight blue. The same audit reports agreement for Example 6.1. This discrepancy is limited to the stated construction and its transcription; it is not a refutation of the paper's main theorem or of Exoo's lower-bound result. It should be presented as an independently reproducible observation pending external author/researcher review, not as a definitive erratum.

### 4.5 Structured K43/K44 families and repair neighbourhoods

The repository's PR #96 evidence ledger records a non-Exoo candidate-generation and repair programme. In the archived 12-candidate repair campaign [14], six candidate-specific neighbourhood formulas were reported UNSAT with DRAT-trim acceptance, two returned UNKNOWN, and four reached the configured repair-attempt cap. The six checked proofs exclude only the corresponding candidate, movable-vertex set, frozen assignments, and exact CNF; they are not global exclusions.

The same evidence ledger records a three-block K43 model (637 variables; 1,925,197 clauses) and a three-block K44 model (666 variables; 2,172,017 clauses), both ending UNKNOWN at the configured conflict budget. A relaxed two-block K44 model released 44 cross-block edges, used 77 variables, and produced an UNSAT result with an independently accepted DRAT-trim proof. This last result excludes only the exact restricted two-block family encoded by that formula. It does not imply that no K44 colouring exists.

The PR #96 workflow changes also separate long-running research campaigns from routine validation: the full SMS K43 and unrestricted Ge Example 6.2 buffer-pool workflows are manually dispatched rather than automatically triggered by pushes or pull requests. No new research campaign is initiated by this manuscript update.

## 5. Limitations

The current work has important limitations:

1. No RRE-verified 43-vertex colouring without a monochromatic K_5 is claimed.
2. The 328 supplied 42-vertex representatives are not proved to be a complete catalogue.
3. Fixed-core UNSAT results apply only to the exact fixed-core extension formulas.
4. Bounded DFS results and UNKNOWN solver outcomes do not prove nonexistence.
5. Benchmark throughput depends on hardware, compiler, build flags, and measurement conditions; it should not be generalized beyond the recorded environment.
6. The Ge et al. Example 6.2 count discrepancy requires independent external review before any correction claim.
7. The six PR #96 neighbourhood proofs and the restricted two-block K44 proof do not establish unrestricted nonexistence; the three-block K43/K44 UNKNOWN outcomes are inconclusive.\n8. The local circulant census recorded in the experiment ledger is a restricted-family computation; its local archive is not yet part of the permanent versioned evidence release and is not used here as a publication-grade global claim.\n9. The paper is a working manuscript. All raw artifacts, manifests, source commits, and citations must be checked again against the exact release snapshot before submission.

## 6. Reproducibility

The source repository provides installation instructions, tests, experiment protocols, evidence indexes, and detailed reports. A reader should:

1. clone the exact cited commit;
2. install the documented Python and optional native dependencies;
3. run the test suite;
4. retrieve the exact archived artifact identified in the relevant report;
5. verify the archive SHA-256 before extraction;
6. verify internal formula/proof/output hashes;
7. rerun the independent graph or proof checker;
8. preserve the distinction between the encoded problem and any broader mathematical claim.

Actions artifacts may expire. A journal or preprint submission should cite a permanent versioned release and DOI rather than relying only on temporary CI artifacts.

## 7. Data and code availability

The source code, tests, experiment protocols, and the reports cited in this manuscript are publicly available in the RRE GitHub repository. The repository URL is given above. The manuscript's computational claims are tied to the specific reports, commits, and artifact identifiers cited in the text. GitHub Actions artifacts are temporary and may expire; at the time of this manuscript snapshot, a permanent versioned release and Zenodo DOI have not yet been verified. Accordingly, this draft is not yet a final archival publication. Before submission, the authors will freeze the exact source commit, preserve the raw inputs, formulas, proofs, logs, and manifests in a permanent release, recompute all SHA-256 checksums, and cite the resulting DOI.

The reported 328-core results are reproducible only for the 328 supplied representatives and the exact fixed-core extension encodings described above. The manuscript does not assume that the supplied collection is exhaustive. Raw campaign outputs and the independent verification scripts should accompany the archival release.

## 8. Author contributions, use of AI tools, and declarations

The author formulated the research question, selected the mathematical search directions, specified the verification and provenance requirements, reviewed the computational evidence, and is responsible for the interpretation and claims in this manuscript. AI-assisted tools were used during software development for code drafting, modification, and debugging. Their use does not replace the author's responsibility for understanding, reviewing, testing, and validating the submitted work. The final archival version should identify the relevant tools and comply with the target venue's disclosure policy.

**Competing interests:** The author declares no competing interests.

**Funding:** No external funding is reported for this work.

**Ethics statement:** This work uses mathematical objects, public software, and public computational datasets; it involves no human participants or animal subjects.

## 9. Future work\n\nThe next mathematical search directions are deliberately framed as hypotheses and candidate-family studies, not results. One direction is to perturb circulant seeds by a small, explicitly defined edge set, with a complete formula that accounts for both destroyed and newly created monochromatic K5s. Another is to study two-block circulant constructions and their relaxations. Any SAT/UNSAT conclusion must state the precise orbit variables, released edges, symmetry assumptions, and proof scope. To infer a statement about all colourings, an additional completeness or reduction theorem would be required.\n\n## 10. Conclusion

RRE provides a reproducible computational environment for studying the gap in the known bounds for R(5,5). The documented fixed-core campaign, native-search parity measurements, multi-engine experiment, and published-construction audit illustrate a workflow in which graph validation, proof checking, and provenance are treated as first-class components. The experiments reported here do not establish a new Ramsey bound. Their value lies in explicit problem scoping, independently checkable evidence, and a reusable open-source infrastructure for further investigation.

## References

[1] G. Exoo, “A lower bound for r(5,5),” *Journal of Graph Theory*, 13(1), 97–98, 1989. https://doi.org/10.1002/jgt.3190130113

[2] V. Angeltveit and B. D. McKay, “R(5,5) <= 46,” *Journal of Graph Theory*, 112(3), 198–208, 2026. https://doi.org/10.1002/jgt.70029

[3] S. P. Radziszowski, “Small Ramsey Numbers,” *The Electronic Journal of Combinatorics*, Dynamic Survey DS1, revision 18, 24 April 2026. https://doi.org/10.37236/21

[4] N. Wetzler, M. J. H. Heule, and W. A. Hunt, “DRAT-trim: Efficient Checking and Trimming Using Expressive Clausal Proofs,” in *SAT 2014*.

[5] RRE, “328 Fixed-Core Extension Checks from 42 to 43 Vertices,” experiment report and archived rerun, docs/MCKAY_328_FIXED_CORE_EXTENSION_REPORT.md.

[6] RRE, “C++20 Native DFS Microbenchmark,” docs/CXX20_NATIVE_BENCHMARK.md.

[7] RRE, “R(5,5) Order-43 Multi-Engine Campaign: Run 47636792582,” docs/R55_ORDER43_CAMPAIGN_47636792582.md.

[8] L. Ge, Y. Jayasooriya, A. Qiu, M. Sun, and V. Yuan, “Study of Exoo's Lower Bound for Ramsey number R(5,5),” arXiv:2212.12630, 2022. https://arxiv.org/abs/2212.12630


[9] G. Audemard and L. Simon, “Predicting Learnt Clauses Quality in Modern SAT Solvers,” *Proceedings of IJCAI-09*, 399–403, 2009. https://ijcai.org/proceedings/2009/74

[10] N. Eén and N. Sörensson, “An Extensible SAT-solver,” *Theory and Applications of Satisfiability Testing*, LNCS 2919, 502–518, 2003. https://doi.org/10.1007/978-3-540-24605-3_37

[11] L. de Moura and N. Bjørner, “Z3: An Efficient SMT Solver,” *Tools and Algorithms for the Construction and Analysis of Systems*, 337–340, 2008. https://doi.org/10.1007/978-3-540-78800-3_24

[12] H. Barbosa et al., “cvc5: A Versatile and Industrial-Strength SMT Solver,” *TACAS 2022*, LNCS 13243, 415–442. https://doi.org/10.1007/978-3-030-99524-9_24

[13] B. D. McKay and A. Piperno, “Practical Graph Isomorphism, II,” *Journal of Symbolic Computation*, 60, 94–112, 2014. https://doi.org/10.1016/j.jsc.2013.09.003\n\n[14] Ramsey Research Engine, “Evidence Ledger — PR #96: Non-Exoo K43/K44 Structured Search,” project evidence report, 2026. https://github.com/Nexora88/Ramsey-Research-Engine/blob/main/EVIDENCE_PR96_2026-12-22.md
