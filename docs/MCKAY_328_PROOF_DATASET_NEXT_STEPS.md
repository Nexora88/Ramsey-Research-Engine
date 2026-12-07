# McKay 328 fixed-core extension proofs — dataset hardening plan

## Current verified scope

The project has a completed GitHub Actions experiment:

- Workflow run: [47552055272](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47552055272)
- Source commit: `95186e6012c3fe69e45396f4af7a819e074c8273`
- Artifact: `rre-mckay-42-to-43-run-47552055272`
- Artifact ID: `15946690145`
- Artifact size: 3,336,852 bytes
- Downloaded raw ZIP SHA-256 (independently computed during this audit): `099e3e27ac2c09d1ca10a02df0863e74b26f9811fa2231f8d4eb8d01c14c7816`
- Downloaded ZIP structure audit: 986 entries; 328 per-core manifests; 328 unique core hashes; 328 unique CNF hashes; 328 UNSAT records; 328 terminal records; 328 external DRAT-trim `verified: true` records
- Independent payload-integrity pass over the downloaded ZIP: all 328 CNF file hashes matched both their manifest and DRAT-trim record; all 328 DRUP hashes matched their manifest and DRAT-trim record; all 328 directory core hashes matched the per-core manifest; all 328 checker outputs contained literal `s VERIFIED`; zero integrity mismatches
- GitHub artifact expiry: 2027-01-04T18:11:50Z
- Workflow conclusion: success
- Reported experiment result: 328/328 supplied fixed-core extension instances UNSAT; 328/328 DRAT-trim accepted proofs; zero SAT extensions and zero UNKNOWN instances.
- Report: [MCKAY_328_FIXED_CORE_EXTENSION_REPORT.md](MCKAY_328_FIXED_CORE_EXTENSION_REPORT.md)

The result is about the 328 supplied labelled cores. It is not a completeness theorem for all 42-vertex Ramsey colourings. The 328 colour complements are mathematically equivalent extension instances: complementing all old edges and inverting the 42 new-edge colours preserves satisfiability. Thus the result covers 656 oriented colourings by 328 proof instances, not 656 independent solver proofs.

## Stronger public dataset target

Publish a versioned, reproducible dataset containing one row per supplied core and a linked proof bundle. Each row must record:

- source record index, source graph6 record, core SHA-256, and complement-pair ID;
- source catalogue URL, licence/attribution, pinned source bytes and SHA-256;
- exact deterministic extension-CNF SHA-256, variable count, clause count, red/blue K4 counts;
- solver name/version, command/configuration, exit status, wall time, sampled peak RSS;
- raw DRUP proof SHA-256 and byte count;
- DRAT-trim source commit, build recipe, executable SHA-256, command, exit status and literal `s VERIFIED` output;
- independently reconstructed-CNF hash match and independent graph/core validation result;
- explicit state: `verified_unsat`, `sat_witness`, or `inconclusive`.

The public package should include the original catalogue bytes, all 328 CNFs, all 328 DRUP proofs, per-core manifests, a campaign-level manifest, a CSV/JSONL index, a verifier script, and a reproduction guide. Preserve the exact raw Actions artifact unchanged; publish its SHA-256 and the SHA-256 of every extracted file. Do not rely on the Actions retention window as permanent storage.

## Required hardening before publication

1. **Independent formula reconstruction.** Re-read the pinned graph6 catalogue, reconstruct each fixed-core extension formula from the documented definition, serialize canonical DIMACS, and compare byte-for-byte hashes with the archived CNFs. Reject a proof if the formula, core digest, variable mapping, or clause count differs.
2. **Fresh proof verification.** Run the pinned DRAT-trim binary against every reconstructed CNF/proof pair. Do not trust saved `proof_verified` booleans or workflow summaries. Capture full checker output and exit codes.
3. **Independent implementation cross-check.** Keep the current RRE core verifier and independent clique verifier; add a separately implemented extension-CNF checker that validates every clause against the core's monochromatic K4s. For SAT results, reconstruct the 43-vertex graph and run both graph verifiers.
4. **Complement audit.** For every source record, verify complement involution and verify the extension-satisfiability equivalence by an explicit variable-inversion mapping. Record the paired graph digest; do not count complements as independent source records.
5. **Integrity and completeness accounting.** Require exactly 328 unique source records, 328 unique core hashes, 328 manifests, and 328 accepted proof pairs. Missing, duplicate, mismatched, timed-out, or unverified records must prevent a dataset-wide `all_verified` flag.
6. **Reproducible release.** Publish a tagged GitHub Release and a Zenodo deposit with the source snapshot, code commit, complete proof bundle, checksums, licence/attribution, and a machine-readable citation. Include the Actions run only as provenance, not as the permanent archive.

## Additional analyses that increase scientific value

- Publish degree sequences, degree histograms, edge counts, red/blue K4 counts, and graph invariants for all 328 cores and their complements.
- Group cores by isomorphism class using a pinned canonicalizer; report labelled duplicates and isomorphism classes separately.
- Report automorphism-group sizes and orbit information where independently reproducible.
- Compare clause density and DRAT proof size/time against K4 counts and graph invariants. Treat correlations as descriptive, not causal.
- Add a small independent checker implementation and mutation tests: alter one core edge, one CNF literal, one proof byte, one variable map, and one manifest hash; every corrupted package must fail closed.
- Preserve solver and checker versions, deterministic build inputs, hardware/runtime metadata, and all UNKNOWN/failed attempts.

## Acceptance criteria

The dataset is ready for public scientific release only when all 328 source instances have unique provenance, their CNFs have been independently reconstructed, and every exact proof has been freshly accepted by the pinned external checker. The Release/Zenodo payload must be downloaded and re-hashed after upload.

## Mathematical interpretation

For each of the 328 supplied cores, an accepted UNSAT proof establishes that this particular fixed labelled 42-vertex colouring has no valid one-vertex extension. By colour-complement symmetry, the paired orientation has no extension either. This does not show that the catalogue contains every possible 42-vertex core, does not prove unrestricted order-43 UNSAT, and does not establish a new value or bound for R(5,5).
