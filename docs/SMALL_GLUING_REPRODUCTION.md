# Small reproduction: excess identity and exact edge gluing

Based on Angeltveit & McKay (2026), arXiv:2409.15709.

1. Equation (1.2) is implemented in doubled-integer arithmetic:
   sum_v [2(e(F-v)-e(F+v)) - d(v)(n-2d(v))] = 0.
   The test checks this identity for every labelled simple graph on five
   vertices (2^10 = 1,024 graphs).
2. The edge-gluing primitive identifies a labelled common induced subgraph,
   fixes all edges internal to either pointed input, exhaustively enumerates
   every cross-edge colour assignment, and retains only graphs with no
   monochromatic K5. A small K4-overlap example is fully enumerated.
3. The paper's coarse excess arithmetic 46 - 5(4+4) = 6 is encoded as a
   transparent calculation. The exception caps of four are inputs from the
   paper's proved gluing/case analysis; this module does not establish them.

Scope limitation: this is a small reproducibility unit test, not a census of
R(4,5,n), not the paper's LP system, not the full Theorem 5.4 gluing campaign,
and not a new proof of R(5,5)<=46. It must not be described as reproducing
the full 2026 proof.

Reference: https://arxiv.org/abs/2409.15709, equations (1.2), Section 4,
Proposition 5.3 and Theorem 5.4.
