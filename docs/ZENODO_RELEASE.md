# Zenodo release and DOI workflow

> **Current repository status (28 December 2026):** The `Nexora88/Ramsey-Research-Engine` repository is already enabled in Zenodo's GitHub integration. GitHub currently has no published releases, so Zenodo has not yet minted a version-specific DOI. Do not create the first archival release until the intended source revision and its research evidence have passed review.


RRE already includes `.zenodo.json` and `CITATION.cff`. These files provide deposition and citation metadata; they do **not** connect a GitHub repository to a Zenodo account or create a DOI by themselves.

## One-time account connection

1. Sign in to [Zenodo](https://zenodo.org/) using the account that should own the software deposit.
2. Open the GitHub integration in Zenodo account settings.
3. Enable the `Nexora88/Ramsey-Research-Engine` repository.
4. Confirm the repository is public and that Zenodo is authorized to read its releases.

The account owner must perform this authorization in Zenodo. A repository workflow cannot safely grant that account-level permission.

## Versioned release procedure

1. Complete review and CI for the exact commit to be archived.
2. Create an immutable GitHub Release with a semantic version tag (for example, `v0.1.0`) and release notes describing the code, data, and evidence scope.
3. Wait for Zenodo to ingest that release and create its version-specific DOI and concept DOI.
4. Open the Zenodo record and verify the title, creator, ORCID, license, version, and uploaded source archive.
5. Add the **verified** DOI to `CITATION.cff`, README badges, and the citation record only after checking the record page. Never invent or pre-fill a DOI.
6. Preserve the exact release tag, commit SHA, Zenodo record URL, DOI, and evidence manifest together.

## Research-integrity gate

A Zenodo DOI archives a software release; it does not validate a mathematical claim. RRE's current R(5,5) research status must remain explicit in release notes. UNKNOWN, timeout, incomplete cube coverage, or unverified proof output must never be described as a successful exclusion or solution.

Temporary GitHub Actions artifacts are diagnostic outputs, not a permanent archival substitute. Before depositing a research campaign, include the reproducible inputs, exact formula hashes, solver/checker versions, raw logs, proof files where available, and SHA-256 manifest.
