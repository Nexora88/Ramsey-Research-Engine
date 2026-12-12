# RRE research status and evidence archive — 2026-12-12

This note records the verified scope of the December 10–12, 2026 RRE work.
It is an evidence index, not a claim that R(5,5) has been solved.

## Integrated implementation

- PR #71 merged into `main` on 2026-12-12 (squash merge commit
  `b40e74364b14cee530d3d7cc6670f996f2078722`).
- Implements exact one-vertex SAT extension CNFs, blocking-clause enumeration,
  independent child validation, canonical marked-neighbourhood identity,
  checkpoint/resume, proof-bound residual UNSAT enumeration, K20–K24 cyclic
  seed generators, and reproducibility workflows.
- PR #72's two-file inside-out smoke test/protocol was recreated as PR #73
  against `main` because the squash merge changed the ancestry of the original
  stacked branch. PR #73 is pending its own Actions checks at archive time.
- Original PR #72 is closed unmerged to avoid reintroducing PR #71's changes.

## Verified experiment results

### McKay 42-to-43 extension pilot

- Workflow run: [48813290896](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48813290896)
- Artifact ID: `16537842489`
- Scope: 10 selected fixed 42-vertex cores.
- Result: all 10 one-vertex extension CNFs were UNSAT; all 10 supplied DRAT
  certificates passed independent DRAT-trim verification.
- Interpretation: excludes a one-vertex extension of each of these exact 10
  labelled input cores. It does not exclude all 42-vertex cores or all K43
  colourings.

### Independent audit of the 328-core extension package

- Workflow run: [48813290802](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48813290802)
- Artifact ID: `16537807602`
- Result: 328/328 CNFs independently rebuilt with exact matches; 328/328
  supplied DRAT certificates independently verified; no audit failures.
- Scope limitation: the audit covers the supplied 328 labelled McKay inputs.
  It does not prove that the catalogue is complete.

### Switch discovery

- Workflow run: [48813290716](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48813290716)
- Result: 13,776 singleton-cut switch candidates tested; 13,776 rejected by
  the full K5 validator; zero valid candidates and zero new canonical
  representatives.
- Scope limitation: only this tested singleton-cut transformation family.

### K43 multi-candidate hitting-set repair

- Workflow run: [48813290628](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48813290628)
- Result: 12 unique candidates prepared; 8 repair attempts run under the
  configured cap; 6 candidate-specific restricted-neighbourhood UNSAT proofs
  passed independent DRAT-trim; 2 attempts were UNKNOWN; 4 candidates were
  not attempted due to the cap.
- Interpretation: the six proofs exclude only their exact restricted repair
  neighbourhoods. No K43 witness was found.

### Inside-out PR #72 workflow snapshot

- Campaign run: [48849520319](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48849520319)
  — completed successfully; artifact SHA-256:
  `728e3e09503526c3fb523957911c832bfa61da2bd58e12854de95af31875d409`.
- Multi-candidate repair run: [48849520186](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48849520186)
  — completed successfully; artifact SHA-256:
  `784aa2e6af1a832b031a33d6ea490396e992973f21c3d2ccbc6ca8d861692667`.
- 42-to-43 extension pilot: [48849520310](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48849520310)
  — completed successfully; artifact SHA-256:
  `44e84a7ae4a4e108cf0fa445a5e6cc8e2efcda1fa2c8b472a9e09297c3d5c282`.
- These are successful workflow executions. A successful job conclusion alone
  is not a mathematical witness or unrestricted impossibility proof.

## Evidence retention

GitHub Actions artifacts are linked from their workflow runs above. Their
retention is finite and the listed artifacts had expiry dates in January or
March 2027 when checked on 2026-12-12. Download and preserve the ZIP files,
their SHA-256 digests, and the original graph6 inputs in a durable release or
external archival deposit before those dates.

The original source catalogue is already committed in
`data/mckay_r55_42some.graph6` (328 records, 47,888 bytes) with its provenance
in `data/mckay_r55_42some.yml` and `docs/MCKAY_42_CATALOG.md`. The recorded
SHA-256 is
`067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.
The source attribution points to Brendan D. McKay's ANU catalogue and direct
graph6 URL; the repository documents the pinned transport mirror and CC BY 4.0
licence. The audit ZIP is an audit JSON, while the 10-core pilot ZIP contains
per-core CNF, DRUP, manifest, and checkpoint files. Thus the source input and
provenance are present in the repository; what remains is to bundle the source
file together with the experiment ZIPs and manifests in a durable release/DOI
deposit before the Actions artifacts expire.

## What is and is not established

Established:
- PR #71 implementation and its CI/workflow checks completed successfully.
- The supplied 328 extension formulas and DRAT proofs were independently
  rebuilt/verified in the audit run.
- The ten-core pilot's ten restricted extension UNSAT proofs were independently
  verified.
- The tested switch family produced no valid new candidate.
- The small inside-out smoke test and protocol are in PR #73; its fresh Actions
  checks are still pending at the time of this archive.

Not established:
- No verified K43 witness.
- No unrestricted proof that K43 is impossible.
- No proof that the supplied McKay 42-core catalogue is complete.
- No completed 22/24/26-vertex inside-out source campaign.
- No accepted universal common-neighbour-13 bound.
- No LP pruning cuts integrated as proven constraints.
- No complete reproduction of the LP/gluing proof from the 2026 paper.

## Next research tasks

1. Keep the committed 328-core graph6 input pinned by its existing provenance
   manifest and include that exact file in every durable experiment archive.
2. Run 22-, 24-, and 26-vertex induced-seed extraction as separate,
   canonicalized, fully manifested campaigns.
3. Implement multi-switch/Kempe transformations as a separately identified
   discovery family and validate every output with the independent K5 checker.
4. Derive LP inequalities explicitly and exhaustively compare cut/uncut
   feasible sets on small orders before using any cut for pruning.
5. Preserve full artifacts and source inputs in a durable tagged release/DOI
   archive when the release tooling and source catalogue are available.

No result in this archive claims that R(5,5) has been solved.
