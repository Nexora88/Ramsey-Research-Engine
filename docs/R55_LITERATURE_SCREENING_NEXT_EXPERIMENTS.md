# R(5,5) Literature Screening and Next Experimental Ranges

**Status:** research-planning note; not a proof and not a claim of a new Ramsey bound.  
**Literature cutoff used here:** 2026-12-06.  
**Current established interval:** 43 <= R(5,5) <= 46.

## 1. Decision rules

For a two-colouring of K_n:
- A fully verified colouring with no monochromatic K5 proves R(5,5) >= n+1.
- A complete UNSAT proof for the unrestricted K_n colouring formula, independently checked, proves R(5,5) <= n.
- SAT on a restricted family proves existence only if the resulting full graph is independently checked.
- UNSAT on a fixed-core or candidate-specific repair formula excludes only that restricted extension neighbourhood.
- UNKNOWN, timeout, resource exhaustion, or a solver exit without a checked proof is inconclusive.

## 2. Literature findings

### 2.1 Current bound and main structural result
Angeltveit and McKay, *R(5,5) <= 46*, Journal of Graph Theory 112(3), 198-208 (first published 20 March 2026), DOI: https://doi.org/10.1002/jgt.70029 ; author preprint: https://arxiv.org/abs/2409.15709.

The paper proves the upper bound using linear programming plus large-scale case checking, with independent implementations by both authors. Its central structural route is not a flat SAT attack on all 2-colourings:
- Since R(4,5)=25, a hypothetical (5,5)-good graph on m vertices must have m-25 <= degree(v) <= 24.
- Thus for m=43, degrees are 18..24; m=44: 19..24; m=45: 20..24; m=46: 21..24.
- It studies the (4,5)-good neighbourhood graphs and dual neighbourhoods, uses edge-count thresholds, gluing along an edge, subgraph-counting identities and LP.
- For m=46 it uses selected dense (4,5)-good graph classes on 21,22,23,24 vertices. Complete censuses of the smaller classes would be infeasible; estimated class sizes for orders 21,22,23 are enormous.
- The authors estimate about 15 CPU-years for the relevant census, another 15 CPU-years for gluing, and about 50 additional CPU-years for independent replication.

**Implication:** the most promising UNSAT route is structural reduction inspired by this proof, not merely increasing the conflict budget of the current unrestricted CNF. A new proof for K43/K45 would need its own complete coverage argument; the degree ranges above are necessary conditions, not sufficient filters by themselves.

### 2.2 Exoo construction and near-witness search
Exoo, *A lower bound for r(5,5)* (1989), DOI: https://doi.org/10.1002/jgt.3190130113, gives a K42 colouring and hence R(5,5)>=43.

Ge et al., *Study of Exoo's Lower Bound for Ramsey number R(5,5)* (2022), https://arxiv.org/abs/2212.12630, reconstruct the cyclic K43 construction, prove the K42 witness details, and analyze variations yielding K43 colourings with very few monochromatic K5s.

**Implication:** for the SAT/lower-bound track, seed generation should prioritize Exoo-derived structured perturbations and the paper's construction variations, rather than only random circulants. A K43 witness would improve the lower bound to 44, but literature context suggests it is a difficult/possibly unlikely target. Near-witnesses are useful search seeds, not evidence of a witness.

### 2.3 SAT, proof certificates, and solver architecture
Li, Duggan, Bright and Ganesh, *Verified Certificates via SAT and Computer Algebra Systems for the Ramsey R(3,8) and R(3,9) Problems*, IJCAI 2025, https://www.ijcai.org/proceedings/2025/292.

The paper reports SAT+computer-algebra methods outperforming SAT-only on those Ramsey instances; a CaDiCaL-only run timed out after seven days on R(3,8), while the integrated approach solved it in 59 hours. It also uses parallel cube-and-conquer for harder instances and produces independently verifiable certificates.

**Implication:** CaDiCaL/Kissat benchmarking is worthwhile, but solver substitution alone is not the strongest research hypothesis. Pair it with structural preprocessing, branching/cube decomposition, and proof checking. Preserve Glucose4 as a baseline. Pin solver versions and proof formats; accept UNSAT only after independent checking.

### 2.4 Symmetry breaking
Graph relabelling gives a legitimate S_n symmetry for unrestricted K_n colourings; colour complementation gives an additional two-colour symmetry. Degree sorting can be a sound representative-selection strategy only when encoded as a valid relabelling symmetry and validated against unrestricted solutions. Full lex-leader constraints require a proved group action/canonicalization and can add substantial encoding cost.

For a fixed hitting-set neighbourhood, the allowed group is smaller: permutations must preserve the frozen coloured subgraph. Permuting the movable vertices while fixing the frozen vertices is valid because all edges incident to movable vertices are variables. Arbitrary full-row sorting is not justified.

## 3. Candidate ranges to prioritize

| Track | Target | Mathematical payoff | Recommended next experiment |
|---|---|---|---|
| A: lower-bound discovery | unrestricted K43 SAT | R>=44 | Exoo-derived near-witness seeds; exact K5 energy; perturbation/local search; every zero-energy candidate independently verified |
| B: exact-value / upper-bound attack | unrestricted K43 UNSAT | with K42 witness, R=43 | structural degree/neighbourhood reduction; derive necessary (4,5)-good neighbourhood classes; LP/cutting planes; complete gluing coverage; certificate |
| C: intermediate upper bound | unrestricted K45 UNSAT | R<=45 | adapt the 2026 degree/gluing/LP framework for degree range 20..24; seek a smaller reproducible reduction before large enumeration |
| D: intermediate lower bound | unrestricted K44 SAT | R>=45 | run only as a separate witness search if a strong structured seed emerges; do not infer from restricted-family SAT/UNSAT |

A K44 witness plus a complete K45 UNSAT proof would establish R=45. A K43 witness plus K44 UNSAT would establish R=44. A K42 witness plus K43 UNSAT would establish R=43. A K43 witness alone only gives R>=44.

## 4. What current repository evidence does and does not establish

- The 328 McKay fixed-core extension campaign excludes one-vertex extensions of the supplied 328 labelled 42-vertex cores (and their colour complements). The supplied catalogue has not been proved exhaustive for all 42-vertex (5,5)-good graphs, so it is not a global K43 UNSAT proof.
- The K43 unrestricted solver campaign returned UNKNOWN/timeouts; no witness or independently checked UNSAT proof was obtained.
- The intensive local-search campaign completed 500 million flips with best energy 260; it did not enter the <=18 movable-vertex repair region.
- The first hitting-set repair used 18 movable vertices / 603 variables / 499,914 clauses and returned UNKNOWN after its conflict budget. Its UNSAT scope was candidate-specific only.
- The multi-candidate 5-million-conflict PR is a bounded exploratory baseline. A successful workflow is not a mathematical SAT/UNSAT result.

## 5. Recommended sequence

1. Finish and archive the current multi-candidate PR experiment. Do not merge it until its code, evidence and experiment outcome are reviewed. Keep PR #28 unmerged pending scientific review.
2. Add an Exoo-variation seed family based on the 2022 paper; benchmark it against the current random-circulant and archived-best baselines under identical budgets.
3. Build a structural feasibility notebook/module for m=43,44,45: degree ranges, neighbourhood orders, (4,5)-good constraints, edge-count bounds and complement symmetry. Do not hard-code necessary conditions as if they were sufficient.
4. Prototype one small complete gluing/LP subproblem and independently cross-check its enumeration before scaling.
5. In a separate solver benchmark, compare Glucose4, CaDiCaL and Kissat on identical frozen CNFs, limits and hardware; record runtime, RSS, proof size, proof-check time and outcome.
6. Add only formally justified symmetry constraints. Test equivalence on small n where exhaustive enumeration is possible, and compare solution sets before running at n=43+.
7. Publish negative results with exact scope, hashes, hardware, solver versions, resource caps and certificate status.

## 6. Explicit non-claims

This note does not claim R(5,5)=43, 44 or 45; does not claim a K43 witness; does not claim the 328-core catalogue is exhaustive; and does not treat UNKNOWN as UNSAT. No Ramsey bound changes as a result of this note.

## References
1. Angeltveit & McKay (2026), https://doi.org/10.1002/jgt.70029 ; https://arxiv.org/abs/2409.15709
2. Exoo (1989), https://doi.org/10.1002/jgt.3190130113
3. Ge et al. (2022), https://arxiv.org/abs/2212.12630
4. Li et al. (IJCAI 2025), https://www.ijcai.org/proceedings/2025/292
5. Radziszowski, *Small Ramsey Numbers*, revision 18 (24 April 2026), https://www.combinatorics.org/ds1
