# Scientific Contributions of RRE

**Researcher:** Ahmet Eymen Bakraç  
**Project:** Ramsey Research Engine (RRE)

## Scope
RRE investigates the classical two-colour Ramsey number R(5,5), using the project baseline 43 ≤ R(5,5) ≤ 46. This project has not solved R(5,5), and no verified K43 witness is claimed. A valid order-n witness requires independent confirmation that neither a graph nor its complement contains K5. A nonexistence claim requires a complete reduction and independently checked proof certificate.

## Verified platform contributions
1. Exact red/blue K5 validation using a simple graph and its complement; imported verification claims are recomputed.
2. Strict graph input and provenance handling. The McKay 42-vertex reference file is pinned by record count, byte count, SHA-256, source attribution, and transport history.
3. Reproducible experiment protocol recording source commit, input/formula hashes, parameters, seeds, platform/tool identity, status, and verification outcome.
4. Python reference implementation with optional C++20 parity tests and independent proof-checker integration.

These are computational infrastructure contributions, not new Ramsey-number theorems.

## Research methods
- **Inside-out induced-subgraph seed campaign (PR #77 merged):** constructs canonicalized induced seed families at orders 22, 24, and 26 from verified 42-vertex inputs. K22 and K26 jobs completed; K24 failed during graph6 decoding with error: need 276 bits, got 264. The offending record is not diagnosed, so K24 output is not accepted.
- **Bounded alternating-cycle edge switches (PR #77 merged):** explores single and vertex-disjoint pairs of alternating 4-cycle edge-colour switches, with invariant checks and exact K5 validation. This is not the classical vertex-colour Kempe-chain operation and is not a completeness result.
- **Ge et al. Example 6.2 bitset audit (PR #76):** second RRE implementation using adjacency bitsets, distinct from the colour-matrix enumerator. CI regression tests examine all 962,598 five-subsets and record 1 red / 11 blue K5s. The raw JSON certificate workflow has been added but must complete; external researcher review remains open. This is a finite example discrepancy only.
- **Compact fixed-edge SAT repair (PR #70 open):** substitutes fixed edge colours to reduce a repair formula. Any UNSAT result is limited to the exact fixed-edge neighbourhood and requires proof checking against the exact formula bytes.

## Student contribution and AI assistance
The student selected the research question and directed the mathematical search strategy, candidate-family priorities, experiment requirements, and proof/evidence standards. AI-assisted tools were used to draft, modify, and debug code and documentation; the project does not claim that every code line was independently hand-written by the student. The student is responsible for learning, explaining, reviewing, and interpreting every submitted component. This disclosure must be retained in the final report and aligned with the current competition's AI-use rules.

## What constitutes a mathematical contribution?
A K43 witness requires a complete graph encoding, stable certificate, SHA-256, independent reconstruction, and exact red/blue K5 validation. A restricted nonexistence result requires a formal family definition, equivalence of encoding, exact formula hash, solver identity, independently checked proof, and explicit scope. The 328-record McKay collection is not assumed complete.

## Competition novelty statement
The defensible contribution at this stage is a student-directed research programme combining mathematically motivated candidate-family choices, exact graph validation, proof-aware finite SAT experiments, provenance, and reproducible experiment accounting. Novelty of a new Ramsey theorem or globally complete search result remains unestablished. The report must distinguish the student's research decisions from AI-assisted implementation, published data, algorithms, and third-party software.

See EXPERIMENT_LEDGER.md, PROOF_STATUS.md, and RELATED_WORK_AND_GAPS.md.
