# RRE research evidence archive index

**Snapshot date:** 2026-12-29 (includes the verified K42 switch-family artifact; verify retention at release time)  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Scientific status:** the known interval remains \(43 \le R(5,5) \le 46\). None of the benchmark artifacts below establishes a new Ramsey-number bound.

## Verified evidence packages

| Package | Workflow / source | Artifact ID | SHA-256 | Current retention |
| K42 one-vertex-cut switch family | [Run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) | 18079843820 | `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf` | Verify actual retention in GitHub before release |
|---|---|---:|---|---|
| 328 McKay fixed-core extensions | [Run 47616472533](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47616472533), commit `6ae61ab467662b37257986db81027dbe6d084ae9` | 15973308634 | `b10d8a2b170c4e0247a92002d1be7bb059e1a0153f5417a2ad10d7c1549c5943` | 2027-01-05 |
| K43 five-engine research campaign | [Run 47636792582](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792582), RRE revision `f35a9fe07b8c631e956c21898ae0253fc83bff09` | 15991257985 | `e8556dfdec3f918c8897fde8713ee6b178fb344e16eeb9cbbda60c7519057b96` | 2027-01-05 |
| Energy 12 targeted repair | [Run 47636792581](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792581), commit `b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8` | 15988495566 | `d9e6e8c63c6ab25f8504325d6c10b5f0a6d08085828e5ba1c262ffa33060774f` | 2027-03-06 |
| Energy 13 targeted repair | [Run 47636792581](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792581), commit `b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8` | 15987926885 | `7b502412ee17eef36202213cda8085a3741e1658c10f84a867e4650054dfc893` | 2027-03-06 |
| C++20 DFS orders 43–44 | [Run 47567562119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47567562119), commit `d481d8b8c2a4d09f21a8ecf51b291918ebc49102` | 15953240351 | `0fec14e1f3e19cd603ff027e60b14622d57da0918078aa6348d44f23f095514f` | 2027-01-04 |
| C++20 DFS orders 45–46 | [Run 47567562119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47567562119), commit `d481d8b8c2a4d09f21a8ecf51b291918ebc49102` | 15952856440 | `7b23d0177fe2629b98fbb04dd86de3139700c874c26fe12f06a742664500355b` | 2027-01-04 |

The ZIP digests above were recomputed after downloading the artifacts and matched the digests returned by GitHub's artifact API.

## Package-specific verification

### McKay 328 fixed-core extension archive

The 3,336,852-byte ZIP contains 328 CNFs, 328 DRUP proofs, 328 per-core manifests, a campaign summary and checkpoint. A local audit checked:
- 328/328 terminal UNSAT records;
- 328/328 `proof_verified=true`;
- 328/328 external DRAT-trim statuses equal `verified`, with explicit `s VERIFIED` output;
- every CNF hash against its per-core manifest and campaign summary;
- every DRUP hash against its per-core manifest and campaign summary;
- zero mismatches.

Scope is limited to the supplied catalogue and the fixed-core one-vertex extension encoding. This is not an exhaustive classification of all 42-vertex cores.

### K43 five-engine research campaign

The order-43 campaign artifact was downloaded and its ZIP digest matched GitHub's artifact API. The campaign manifest and comparison manifest hashes match. The SAT CNF, both SMT2 formula copies, cvc5 manifest and Z3 manifest hashes were recomputed and matched their recorded values. Python DFS, C++20 DFS, Glucose 4, Z3 and cvc5 all returned UNKNOWN/budget-exhausted outcomes; no SAT witness, DRUP proof or Alethe proof was produced. See [the detailed campaign report](R55_ORDER43_CAMPAIGN_47636792582.md).

### Energy 12 and 13 five-million-conflict repair archives

Both ZIPs were inspected. All five entries in each internal SHA-256 manifest matched the extracted bytes. Glucose 4 and CaDiCaL 1.9.5 returned UNKNOWN at their conflict budgets; Kissat 4.0.4 timed out at the wall-clock limit. The partial Kissat DRAT streams are not certified proofs. Full metrics and scope are in [the 5M benchmark report](EXOO_ENERGY12_13_5M_RESULTS.md).

### C++20 DFS benchmark archives

Both JSON payloads were inspected. All eight configurations show exact Python/native parity at one million decision nodes, with budget exhaustion and no witness. Native throughput ranges from 86.25M to 115.09M nodes/s. See [the C++20 benchmark report](CXX20_NATIVE_BENCHMARK.md).

### Ge et al. Example 6.2 counting audit

The repository contains two independent implementations and a raw JSON certificate workflow. The recorded result is 1 red and 11 blue K5s for the construction as written, compared with 1 red and 8 blue stated in Example 6.2. This is an example-level discrepancy pending independent external review, not a theorem correction. The reported discrepancy is 1 red and 11 blue K5s for the construction as written, versus 1 red and 8 blue stated in Example 6.2. It does not affect the Ramsey bounds.

## Permanent publication status

As of the 2026-12-23 repository snapshot, no verified permanent GitHub Release or Zenodo DOI is recorded. The PR #96 evidence ledger adds further artifact IDs and hashes, including independent 328-core proof re-audit, candidate-neighbourhood repairs, and restricted structured K43/K44 families. Those exact records must be incorporated into the immutable release after digest and embedded-manifest validation. Actions artifacts remain temporary and must not be treated as a permanent research archive.

Recommended publication sequence:
1. Merge the documentation and reproducibility PRs only after all CI checks pass.
2. Download the exact artifacts and verify their SHA-256 digests and internal manifests.
3. Publish the unchanged raw ZIPs, source commit identifiers, reports, and checksums in a versioned GitHub Release.
4. Deposit that release and metadata in Zenodo to obtain a DOI.
5. Cite the DOI and repository commit in any paper or preprint.

Do not remove the scope limitations when publishing. The archive is a reproducibility and benchmark record, not a proof that R(5,5) has been solved.


## PR #96 evidence extension

The merged [PR #96 evidence ledger](../EVIDENCE_PR96_2026-12-22.md) is the authoritative index for its additional artifacts. It records an independent rebuild and fresh DRAT-trim audit of the 328 supplied fixed-core instances, candidate-specific repair neighbourhoods, and structured three-block/two-block K43/K44 formulas. These records must retain their formula-level scope; a restricted two-block K44 UNSAT proof is not a proof of unrestricted K44 nonexistence. The ledger also documents exact artifact identifiers, ZIP hashes, formula hashes, proof hashes, and retention dates.

## Release blockers

- [ ] Download and verify the exact PR #96 artifact set before the earliest stated expiry (2027-01-05).
- [ ] Verify the local circulant census archive and source revision, then decide whether it belongs in the permanent evidence package; it is not treated as publication-grade evidence in the current manuscript.
- [ ] Generate the versioned release only after the artifact manifest is complete.
- [ ] Confirm Zenodo integration and DOI resolution; until then, no DOI is claimed.


### K42 one-vertex-cut switch family — 29 December 2026

Run [52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) tested 13,776 single-vertex-cut switch attempts across 328 supplied order-42 records. The exact K5 verifier rejected all 13,776; there were zero valid candidates, zero new canonical representatives, and zero duplicates. Artifact ID: `18079843820`. ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`. Manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`. This is a negative result for the tested switch family only; it does not establish catalogue completeness or exclude other transformations. Verify artifact availability and retention again before preparing a permanent release.
