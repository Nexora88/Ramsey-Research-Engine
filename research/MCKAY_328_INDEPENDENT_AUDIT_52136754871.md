# Independent McKay 328-core proof re-audit

- Date: 2026-12-27
- Repository: `Nexora88/Ramsey-Research-Engine`
- Source revision: `a51e132d9852ef0354316b26cdea1da58a022c35`
- Workflow: [CI run 52136754871](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52136754871)
- Job: Independent rebuild + fresh DRAT-trim (328 cores)
- Artifact: `rre-independent-mckay-audit-52136754871`
- Artifact ID: `17987016416`
- Downloaded ZIP size: 49,931 bytes
- Downloaded ZIP SHA-256: `d4d9d6d35b2fc95afe2ac5ba4dc17bb8f3551d352b8a03a7cd8c8b81f9ba2f37`

## Audited output

The downloaded artifact contains `independent-audit.json`. Its summary reports:

| Check | Result |
|---|---:|
| Catalogue records | 328 |
| CNFs independently rebuilt with exact byte matches | 328/328 |
| Fresh external DRAT-trim proofs accepted | 328/328 |
| Failures | 0 |
| Elapsed audit time | 75.642 seconds |

The report explicitly identifies the independent implementation as standalone Python with no imports from `rre`. The catalogue SHA-256 is `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.

The ZIP digest was independently recomputed after downloading and matched the GitHub artifact digest. The extracted JSON has the expected schema `rre.independent-mckay-328-audit/v1`; the recorded failure list is empty.

## Interpretation and limits

This is strong independent computational evidence that **none of the 328 supplied, provenance-checked, labelled K42 fixed cores admits a one-vertex K43 extension under the audited encoding**. It does not prove the 328 catalogue is complete, does not rule out K42 colourings outside that supplied catalogue, and is not an unrestricted proof that K43 does not exist. No Ramsey-number bound is changed by this audit.

The raw artifact and source revision should be retained with any future permanent release.
