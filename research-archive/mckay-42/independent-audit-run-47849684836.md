# Independent McKay 328-core audit — 2026-12-07

## Result

The independent audit completed successfully in GitHub Actions run [47849684836](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47849684836), on commit `566b582179afda0d99266a1f43e5d6eede5b9673`.

- Independent implementation: standalone Python; no imports from `rre`.
- Source catalogue SHA-256: `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.
- Supplied fixed labelled cores processed: **328**.
- CNFs independently rebuilt: **328/328**.
- Byte/hash exact matches against archived CNFs: **328/328**.
- Fresh DRAT-trim accepted proofs: **328/328**.
- Failures: **0**.
- Elapsed audit time: **79.023131469 seconds**.
- DRAT-trim source pin: `effa1dcce85c878236f8313133dff1a2b766cd7c`.
- Audit report schema: `rre.independent-mckay-328-audit/v1`.

Every record has matching core, CNF and proof hashes; each fresh checker invocation returned exit code 0 and literal `s VERIFIED`.

## Machine-readable report and integrity

GitHub Actions artifact: [rre-independent-mckay-audit-47849684836](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47849684836)

- Artifact ID: `16072699812`.
- GitHub artifact digest / ZIP SHA-256: `80ccbb0d7179ba3a4bb844e8e05cdb012def7adc88f3ae040b5c211f0a5c9b0d`.
- ZIP size: 50,033 bytes.
- Extracted `independent-audit.json` size: 325,418 bytes.
- Extracted JSON SHA-256: `511799802332d6c0001e7d4e1e80841297455ec9192e01e548aebb561036e793`.
- Artifact expiry: 2027-03-07T15:05:19Z.

The ZIP and extracted JSON hashes were independently computed after downloading the artifact. This summary is committed in the research branch; the machine-readable JSON remains in the linked Actions artifact and in the local downloadable copy distributed with the audit report.

## Scientific scope

This verifies the CNF reconstruction and UNSAT certificates for the **328 supplied fixed labelled 42-vertex cores only**. It does not establish that the source catalogue is complete, does not classify every possible 42-vertex core, and does not prove unrestricted K43 UNSAT or a new Ramsey bound.

## Reproduction

1. Check out commit `566b582179afda0d99266a1f43e5d6eede5b9673`.
2. Download original proof artifact `rre-mckay-42-to-43-run-47552055272` from run [47552055272](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47552055272).
3. Rebuild DRAT-trim at the source pin above.
4. Run `scripts/independent_mckay_extension_audit.py` against `data/mckay_r55_42some.graph6` and the downloaded proof bundle.
5. Compare the generated JSON against the hashes and counts recorded here.
