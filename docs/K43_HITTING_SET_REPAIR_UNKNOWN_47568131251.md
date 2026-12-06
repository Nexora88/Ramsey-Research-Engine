# K43 Hitting-Set Partial-SAT Repair: UNKNOWN Run Archive

**Experiment date:** 2026-12-06  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Pull request:** https://github.com/Nexora88/Ramsey-Research-Engine/pull/28  
**Workflow run:** https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47568131251  
**Workflow job:** 145881961105  
**Source revision:** `dde7eef265cb549fcf73dcea1b0e617bed960b90`  
**Raw artifact:** `rre-k43-hitting-set-repair-47568131251.zip`  
**Artifact ID:** `15967772384`  
**Artifact size:** 69,648,442 bytes  
**Artifact SHA-256 (GitHub artifact metadata):** `e6d0782685acf4b5dbec8117973bb6c8bb6ecfbe14077809d03b0071d2bdf6d4`

## Abstract

The workflow reconstructed the best archived 43-vertex candidate from the prior local-search experiment, enumerated its monochromatic K5 violations, computed a deterministic greedy vertex hitting set, and built an exact SAT repair instance for the resulting candidate-specific neighbourhood. The solver reported **UNKNOWN**. No K43 witness was found, and no UNSAT conclusion was obtained. This is an inconclusive restricted-neighbourhood experiment and does not change the established bounds.

## Exact run configuration and output

| Measure | Result |
|---|---:|
| Candidate order | 43 vertices |
| Starting candidate energy | 260 monochromatic K5 violations |
| Violation hyperedges | 260 |
| Movable vertices (hitting set) | 18 |
| Frozen vertices | 25 |
| SAT variables | 603 |
| CNF clauses | 499,914 |
| Conflict budget | 100,000,000 |
| Elapsed time reported by workflow | 11,587.8243 s (about 3 h 13 min 8 s) |
| Solver status | UNKNOWN |
| Independently verified SAT witness | None reported |
| Independently verified UNSAT proof | None reported |

The run summary recorded the movable vertex set as:
`[1, 3, 4, 6, 7, 9, 10, 15, 17, 20, 21, 27, 32, 34, 35, 37, 39, 42]`.

The generated CNF SHA-256 recorded in the workflow output is:
`90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2`.

The artifact ZIP checksum above is the checksum reported by GitHub's artifact metadata. This archive note records that metadata value; it does not claim a local recomputation of the ZIP hash. The workflow log is the source for the run statistics and UNKNOWN status. The raw ZIP remains the primary evidence object and should be independently inspected and re-hashed before external publication.

## Mathematical scope

Let H be the selected hitting set of vertices. By construction, H intersects every monochromatic K5 violation in the starting candidate. Edges with both endpoints outside H are frozen; edges incident to H are SAT variables. The frozen induced subgraph is therefore required to be K5-free before the exact repair CNF is accepted.

The resulting SAT problem searches only the neighbourhood in which the frozen outside-H edges retain their starting colours. Its outcomes have the following scope:

- **SAT:** a model must be converted to a graph and independently accepted by the RRE graph verifier before it can be called a K43 witness.
- **UNSAT:** only a DRAT-trim-verified proof can exclude this exact candidate-specific hitting-set neighbourhood. It cannot establish unrestricted K43 UNSAT.
- **UNKNOWN / budget exhaustion:** inconclusive; it excludes no graph and changes no Ramsey bound.

For this run the reported status was UNKNOWN. Accordingly, neither the candidate neighbourhood nor unrestricted K43 has been eliminated.

## Interpretation and limitations

The greedy hitting set reduced the movable edge variables from the unrestricted 903 to 603. This is a meaningful reduction, but the remaining formula was still large (499,914 clauses) and consumed the configured 100-million-conflict budget without a conclusive result. The data do not establish that a smaller hitting set would be valid or that a lower conflict budget would finish faster.

Future experiments may evaluate smaller valid hitting sets, multiple candidate seeds, and shorter per-candidate budgets. A smaller set may be used only if it is independently checked to intersect every monochromatic K5 violation and the frozen subgraph is verified K5-free. A restricted UNSAT proof remains local to that candidate neighbourhood.

## Reproducibility

- Workflow: https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47568131251
- Job ID: `145881961105`
- Artifact download page: https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47568131251/artifacts/15967772384
- Artifact ID: `15967772384`
- Artifact SHA-256 (GitHub metadata): `e6d0782685acf4b5dbec8117973bb6c8bb6ecfbe14077809d03b0071d2bdf6d4`
- CNF SHA-256 (workflow output): `90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2`

The repository file `docs/EVIDENCE_ARCHIVE_SHA256SUMS.txt` already contains the raw ZIP checksum. This report adds the run interpretation and CNF digest; it does not replace or modify the raw artifact.

## Conclusion

The experiment completed operationally but returned UNKNOWN mathematically. It produced no verified K43 witness and no verified UNSAT proof. The result is inconclusive and the Ramsey bounds remain unchanged. This distinction must be preserved in any report, release, presentation, or public announcement.
