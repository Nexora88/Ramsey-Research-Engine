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
- **Ge et al. Example 6.2 bitset audit (PR #76 open):** independent finite-count cross-check. The reported discrepancy remains provisional until checks and independent reproduction finish.
- **Compact fixed-edge SAT repair (PR #70 open):** substitutes fixed edge colours to reduce a repair formula. Any UNSAT result is limited to the exact fixed-edge neighbourhood and requires proof checking against the exact formula bytes.

## What constitutes a mathematical contribution?
A K43 witness requires a complete graph encoding, stable certificate, SHA-256, independent reconstruction, and exact red/blue K5 validation. A restricted nonexistence result requires a formal family definition, equivalence of encoding, exact formula hash, solver identity, independently checked proof, and explicit scope. The 328-record McKay collection is not assumed complete.

## Competition novelty statement
The defensible novelty at this stage is the integration of structured graph candidate generation, exact independent validation, proof-aware SAT repair, provenance, and reproducible experiment accounting. Novelty of a mathematical result remains unestablished. The report must distinguish the student's implementation from published data, algorithms, and third-party software.

See EXPERIMENT_LEDGER.md, PROOF_STATUS.md, and RELATED_WORK_AND_GAPS.md.
