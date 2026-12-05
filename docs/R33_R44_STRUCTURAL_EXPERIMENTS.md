# Structural experiments inspired by R(3,3) and R(4,4)

This note separates exact facts from hypotheses for the R(5,5) search.

## Small reference cases

- R(3,3)=6: the five-cycle C5 admits a two-colouring of K5 with no monochromatic triangle. Colour cycle edges red and the complementary five edges blue. Every vertex has red degree 2 and blue degree 2.
- R(4,4)=18: the Paley graph on 17 vertices gives a two-colouring of K17 with neither colour containing K4. Its quadratic-residue adjacency gives degree 8 in each colour; the graph is self-complementary.

These examples demonstrate useful symmetry and regularity in particular extremal witnesses. They do not establish that every extremal Ramsey colouring at the next order has the same properties.

## What transfers safely to R(5,5)?

A 43-vertex K5-avoiding colouring, if one exists, has 42 incident edges at every vertex. A 21-red/21-blue degree condition is a plausible structured subclass to investigate, but it is not a theorem that every 43-vertex witness must be 21-regular. Therefore it MUST NOT be imposed in the unrestricted exact SAT problem. A failed 21-regular search would only eliminate that subclass.

Likewise, cyclic/circulant and two-block constructions are candidate generators, not complete encodings of all graphs. A 43-vertex circulant graph on the cyclic group Z_43 has even degree: its connection set must be closed under negation, and every nonzero element pairs with a distinct negative. Thus a 21-regular graph cannot itself be a simple circulant graph on Z_43. A two-block 22+22 construction has 44 vertices and is a separate nearby-order experiment, not a 43-vertex model.

## Safe experimental plan

1. Keep the unrestricted 43-vertex SAT/DFS formulation unchanged as the complete search target.
2. Add optional, separately labelled candidate generators for circulant, block, and regular subclasses.
3. Every generated candidate must pass the same independent RRE K5 verifier.
4. Any SAT result from a restricted subclass is a valid global witness; any failure/UNSAT result applies only to that restricted subclass.
5. Record the exact construction parameters, graph hash, degree sequence, colour swap, and isomorphism checks for reproducibility.
6. Compare discovered candidates against known catalogues and independently verify every claimed novelty result.

## Root-row balance

For an unrestricted labelled 43-vertex search, fixing the colour of one edge and choosing the more frequent colour as red can be a sound colour-swap normalization. It constrains only the root row, not every vertex degree. It must be derived and tested against the existing encoding before being added.

No 21-regular assumption, 43-vertex circulant assumption, or 44-vertex two-block assumption is used by the fixed-core McKay extension campaign.
