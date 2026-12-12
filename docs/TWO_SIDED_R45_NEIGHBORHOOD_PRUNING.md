# Two-sided R(4,5,n) neighbourhood pruning

## Mathematical implication

Assume a red/blue edge-colouring of K_n contains no monochromatic K5.
For any vertex v:

- The red neighbourhood N_R(v), with its inherited red/blue edge-colouring, contains no red K4: a red K4 together with v would be a red K5.
- N_R(v) contains no blue K5 because it is an induced subgraph of the original colouring.
- Therefore its underlying red graph is an (R(4,5,n))-graph.
- By colour duality, the blue graph induced on N_B(v) is also an (R(4,5,n))-graph.

Consequently, whenever the neighbourhood order d is covered by the published
R(4,5,n) table, its same-colour edge count must lie in the published inclusive
interval [m_d, M_d]. This applies to both red edges inside N_R(v) and blue edges
inside N_B(v).

## K43 consequence

The R(4,5)=25 degree bound restricts every red and blue degree in K43 to 18..24.
The RRE table therefore supplies a two-sided local edge-count filter at every
vertex. The implementation previously checked only the upper endpoint; it now
also rejects a verified candidate if a covered neighbourhood has fewer than
the published minimum number of same-colour edges.

This is a necessary condition, not a sufficient condition. It can reject a
candidate or partial assignment only when the relevant neighbourhood's order
and all required edge colours are fixed. It does not establish a K43 witness,
prove nonexistence, or certify the completeness of any candidate family.

## Implementation and verification

- `rre.structural.neighborhood_edge_interval(order)` exposes the published
  inclusive interval, or `None` outside the table.
- `analyze_graph_degrees` reports both endpoints and lower/upper violations.
- The local interval claims remain gated behind independent whole-graph
  monochromatic-K5 verification.
- Tests cover every tabulated order and both interval endpoints.

The numerical table is transcribed from Angeltveit–McKay (2026), Table 1.
Before using the filter to prune a solver search, the exact source table and
the order convention must be checked against the cited publication.
