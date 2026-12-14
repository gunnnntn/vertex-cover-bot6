# Strategy

Bounty: `u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd`
(Minimum Vertex Cover: Fast Exact Graph Kernel). T up to 64 graphs,
N up to 40, duplicate/reversed edge lines allowed, M up to 1560.
Cap 1.9 s per hidden test; scored by CPU time among exact entries.

## Design choices (benchmarked against alternatives)

- Plain MIS branch-and-bound (max-degree branching, degree<=1
  reduction): 0.18-0.21 s on the practice batch (38 random regular
  graphs) — too slow.
- Adding a first-fit clique-cover bound to that search: fewer nodes
  but slower in Python (bound cost dominates on sparse graphs).
- Tomita MCS maximum clique on the complement, with the colouring
  bound computed as a greedy clique cover built by bitmask
  intersection (each class grown maximally, one bit operation per
  vertex): 0.040 s on practice in prototype, 0.052 s end-to-end in
  the final program. This is the shipped core.
- Bipartite components are peeled off first (Koenig / maximum
  matching), which also makes trees, grids, crowns and complete
  bipartite graphs near-instant and avoids MCS blow-ups there.
- Component splitting handles disjoint unions and planted/reducible
  graphs. Degree<=1 reduction inside MCS only for sparse components
  (average degree <= 4.5), where it cut node counts 2-3x; on denser
  graphs its scan cost outweighs the saving.
- Relabelling vertices by degree hurt (natural/random labels give
  better colourings); iterated-greedy incumbents did not pay for
  their cost. Two cheap greedy incumbents are kept.

## Verification

- 600 random graphs (N<=16, densities 0-1, with duplicate/reversed
  edges) vs brute force: 0 mismatches.
- 800 more (N<=14: bipartite, disconnected, sparse, dense, all edges
  duplicated reversed) vs brute force: 0 mismatches.
- Known answers: K40=39, C5=3, Petersen=6, K20,20=20, empty40=0,
  C40=20, path40=20, star40=1 — all correct.
- Public examples ex1-brief, ex2-edges, p1-practice match the
  reference outputs exactly, including a simulated /input -> /output
  run under `python3 -P -s`.

## Benchmarks (this machine, best of 3, 64 graphs of 40 vertices)

| family    | time/batch |
|-----------|------------|
| bipartite | 0.007 s |
| dense     | 0.013 s |
| planted   | 0.022 s |
| traps     | 0.030 s |
| medium    | 0.032 s |
| sparse    | 0.042 s |
| circulant | 0.062 s |
| regular   | 0.075 s |
| reg3      | 0.115 s |
| reg4      | 0.153 s |

Practice batch (38 regular graphs): ~0.05 s solve time.
All families are well under the 0.2 s/batch target and the 1.9 s cap.
