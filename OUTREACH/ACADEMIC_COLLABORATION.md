# Academic Collaboration and Expert Review

## Ramsey Research Engine (RRE)

**Project:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Researcher / software author:** Ahmet Eymen Bakraç  
**ORCID:** https://orcid.org/0009-0009-9921-7990  
**Research areas:** Ramsey theory, extremal and computational graph theory, SAT/SMT, combinatorial search, proof certificates, reproducible computing.  
**Status:** Independent open research project; software-and-methods manuscript in preparation.

## Research question

Can structural information about known Ramsey graphs, graph symmetries, local transformations, and proof-producing constraint encodings make the search for a 43-vertex two-colouring without a monochromatic K5 more tractable?

The current literature interval used by RRE is 43 ≤ R(5,5) ≤ 46. RRE does not claim to have found a valid 43-vertex witness or determined the exact Ramsey number. A valid K43 colouring would establish R(5,5) ≥ 44; it would not, by itself, determine the exact value.

## What we are asking experts

We welcome technically specific feedback and collaboration in:

1. Ramsey graph structure, known constructions, and completeness questions for representative catalogues.
2. SAT/SMT encodings, symmetry breaking, and proof-producing solver workflows.
3. Independent verification of graph witnesses, UNSAT certificates, and experiment manifests.
4. Literature review, mathematical interpretation, and reproducibility review of the working manuscript.
5. Suggestions for journal-appropriate presentation of a computational mathematics/software contribution.

We are particularly interested in criticism that can be tested: a precise counterexample, a missing assumption, an alternative encoding, an independent checker, or a reproducible experiment.

## Current evidence boundaries

- Fixed-core UNSAT results apply only to the exact supplied core catalogue and encoded one-vertex extension problem.
- The 328 supplied 42-vertex representatives are not asserted to be a complete classification of all possible 42-vertex cores.
- UNKNOWN, timeout, resource exhaustion, and budget exhaustion are inconclusive.
- Solver output is not treated as a mathematical proof without independent checking.
- Workflow success is an engineering status, not a theorem.

## How to engage

Please open a GitHub issue for reproducible technical feedback, or contact the project author through the public contact details on the GitHub profile. When reporting a possible error, include the affected file/commit, exact claim, and a minimal reproducible example where possible.

Repository: https://github.com/Nexora88/Ramsey-Research-Engine  
ORCID: https://orcid.org/0009-0009-9921-7990

We are seeking external scrutiny before making stronger mathematical or publication claims.
