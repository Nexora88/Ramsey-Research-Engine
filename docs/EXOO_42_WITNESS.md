# Exoo's 42-vertex witness for R(5,5) >= 43

## Mathematical statement

A simple graph G on 42 vertices with neither a 5-clique nor an independent
set of size 5 is a two-colouring of K_42 with no monochromatic K_5. It
therefore proves R(5,5) >= 43.

The repository fixture is the graph6 record in
`data/exoo_r55_lower_43.graph6`. It is a single graph, not the entire
catalogue of known 42-vertex Ramsey graphs.

## Provenance (distinguish mathematics from data transport)

1. **Primary mathematical publication:** Geoffrey Exoo, “A lower bound for
   r(5, 5),” *Journal of Graph Theory* 13 (1989), 97–98.
   DOI: https://doi.org/10.1002/jgt.3190130113
   The publisher's abstract states that the paper describes a K5-free
   two-colouring of K42 and establishes the lower bound 43.
2. **Expository reconstruction:** Lachlan Ge, Yasiru Jayasooriya, Alex Qiu,
   Michael Sun, Victor Yuan, “Study of Exoo's Lower Bound for Ramsey number
   R(5,5)” (2022), https://arxiv.org/abs/2212.12630. This paper explains the
   construction and supplies detailed arguments for the no-monochromatic-K5
   property, including the blue-K5 check.
3. **Data transport copy:** the graph6 record was obtained from the public
   GitHub mirror
   https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/ramsey/ramsey-5-5-lower-43.g6.
   Its accompanying metadata identifies the source as Geoffrey Exoo's
   construction page, https://isu.indstate.edu/ge/RAMSEY/g55.42, and says it
   was downloaded from there. The mirror is a transport copy, not the
   mathematical authority.
4. **Independent catalogue cross-reference:** Brendan McKay's ANU Ramsey
   graph data page describes the 328 representatives in `r55_42some.g6`
   and states that the other 328 known graphs are their complements:
   https://users.cecs.anu.edu.au/~bdm/data/ramsey.html.

**Provenance limitation:** the Exoo construction page was not directly
retrievable during this integration. Consequently, the exact byte-for-byte
identity between the mirror record and the current contents of Exoo's
historical page has not been independently re-established here. We preserve
the mirror's source declaration explicitly rather than presenting that
transport step as independently authenticated.

## Reproducible integrity record

- Format: graph6, one record, small-order header
- Vertices: 42
- Edges: 428
- Degree set: {19, 20, 21, 22}
- SHA-256 of the graph6 file bytes (including the terminal LF):
  `07e8a521cb26061c2e174e2912f41c9ec52788ab0743598dfec3a6a2c7109afa`
- RRE canonical graph SHA-256:
  `ed60caf0ad5c27900523eefffa99a5eeaf4e37ddd86bb5dc5887557e766587c1`

The graph6 decoder is implemented locally in `rre/graph6.py`; it does not
depend on NetworkX. The test suite invokes RRE's exact bitset verifier on
both the graph and its complement (the verifier's blue search is exactly a
clique search in the complement). The recorded expected outcome is no
monochromatic K5.

## Scope and non-claims

This witness establishes a lower bound only. It does not establish that the
catalogue of 656 known graphs is complete, does not prove that no 43-vertex
Ramsey graph exists, and does not determine R(5,5). A successful RRE run
certifies this finite input under the stated verifier implementation; it is
not a proof of the global upper bound.
