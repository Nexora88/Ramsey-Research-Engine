# Publication Readiness — Ramsey Research Engine

**Snapshot reviewed:** 23 December 2026  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Manuscript:** [RRE computational framework](RRE_COMPUTATIONAL_FRAMEWORK.md)

## Publication track A — software and methods paper

This is the manuscript currently under preparation. Its defensible contribution is an auditable open-source workflow for exact two-colour graph validation, fixed-core SAT encodings, proof checking, native/reference implementation comparisons, and reproducible computational experiments.

It is **not** a paper claiming a new value or bound for R(5,5). The manuscript must preserve the distinctions between:
- a valid graph witness and an unverified SAT model;
- solver UNSAT and an independently checked proof;
- a fixed-core exclusion and a complete classification of all possible cores;
- a bounded search result and an exhaustive mathematical conclusion;
- a green CI workflow and a mathematical theorem.

## Publication track B — mathematical result paper

A separate mathematical paper is not ready. It should be opened only when a genuinely new result has a complete mathematical statement, a formal reduction, raw data and source provenance, independent verification, and external expert review. A verified K43 witness or a complete proof of nonexistence would be a major result; a restricted-family exclusion must be labelled and scoped as such.

The Ge et al. Example 6.2 count discrepancy is not a standalone paper or an erratum at this stage. It remains a provisional, example-level reproducibility observation pending an independent third implementation or external graph-theory review and neutral author correspondence.

## Mandatory pre-submission gates

- [ ] Freeze the exact source commit and manuscript version.
- [ ] Re-run the complete CI/test suite on the frozen commit.
- [ ] Audit every numerical table against raw artifacts and manifests.
- [ ] Verify every formula, graph, and proof hash independently.
- [ ] Preserve all raw inputs, formulas, proof files, logs, and tool versions.
- [ ] Publish a versioned GitHub Release with unchanged evidence packages.
- [ ] Deposit the release in Zenodo and verify the DOI resolves to the exact version.
- [ ] Obtain an independent technical read of the fixed-core encoding and its scope.
- [ ] Obtain an independent review of the Ge Example 6.2 discrepancy before describing it as an error.
- [ ] Select a journal or proceedings venue whose scope fits computational graph theory / experimental mathematics.
- [ ] Follow the venue's authorship, AI-use, data availability, and preprint policies.

## Outreach order

1. Ask graph-theory and SAT/SMT researchers for technical review, not endorsement.
2. Share the manuscript and immutable evidence package after the archive DOI exists.
3. Send a short, evidence-bounded science-media brief after the technical package is public.
4. Never use headlines implying that RRE has solved R(5,5), found its exact value, or overturned a published theorem.

## Current publication status

The manuscript remains a working preprint draft. The repository snapshot reviewed here does not yet establish a permanent release and DOI. Open PR #96 contains additional research and archive work but is excluded from the manuscript's reported results until its checks and evidence are fully reviewed and the changes are merged.

## Venue assessment

- **Journal of Open Source Software (JOSS):** the most natural first venue to assess for the software-focused contribution. JOSS requires research software with clear research application, open-source availability, substantial contribution, good documentation and tests; it also expects evidence of research impact and the paper must not focus on new research results. The new concise `paper.md` and `paper.bib` are a preliminary format draft only. Eligibility is not established; external use/adoption, maintainability, API documentation, installation experience, and review criteria must be audited before submission.
- **Journal of Graph Theory:** not the first target for the current software-only manuscript. Its scope emphasises original theoretical graph research with substantial new ideas. Reconsider only if a mathematically novel theorem, structural result, or complete proof emerges.
- **Experimental Mathematics:** a possible future venue for a formal mathematical result supported by computational experimentation, but the current manuscript does not yet contain a new theorem or a sufficiently novel conjecture/result package.

Venue references:
- JOSS scope and review: https://joss.theoj.org/about
- JOSS submission requirements: https://joss.readthedocs.io/en/latest/submitting.html
- Journal of Graph Theory scope: https://onlinelibrary.wiley.com/page/journal/10970118/homepage/productinformation.html
- Experimental Mathematics scope: https://www.tandfonline.com/journals/uexm20
