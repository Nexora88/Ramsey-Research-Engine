# McKay 42 oriented inventory — run 47841899890

- Source commit: `0a153dac9861fa93fbb3b50dc078b382cfe46331`
- Workflow: [CI run 395](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47841899890)
- Artifact: `rre-mckay-656-inventory-47841899890` (ID `16068758659`)
- Artifact size: 153,012 bytes
- Artifact SHA-256: `74af5df52887a64cf47f4199f4d4839b974209800f3c5ec8d65fe4b24f62da14`
- Artifact expiry at capture: 2027-03-07T14:26:27Z

## Dataset integrity

| Item | Recorded value |
|---|---:|
| Pinned source catalogue records | 328 |
| Oriented records including complements | 656 |
| Source catalogue bytes | 47,888 |
| Source SHA-256 | `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb` |
| CSV inventory SHA-256 | `512951157d7584293cc45384c0047fdbd43d4c455eb25ff3426f8325aada5fd3` |
| graph6 oriented corpus SHA-256 | `88361e44b9f4602fabe08cd68bc72879cf2e64762c15498eaa7b8bdbb411fbc5` |

The source is McKay's `r55_42some.g6` catalogue. Every source record and its colour complement passed both the independent clique verifier and the RRE verifier. Complement involution and graph6 encode/decode round trips passed for all records.

## Interpretation

This is a checked 656-row labelled inventory of the supplied 328 records and their colour complements. It is useful as a reproducible data appendix for degree sequences, degree histograms, edge counts and later graph-invariant analysis. It does not establish that the supplied catalogue is complete or that all 42-vertex cores have been enumerated.

The raw CSV, graph6 corpus and JSON manifest remain in the Actions artifact and are not yet committed as permanent binary/data assets in this repository. GitHub Actions retention is not permanent preservation.
