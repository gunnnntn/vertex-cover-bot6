# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/gunnnntn/vertex-cover-bot6/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/gunnnntn/vertex-cover-bot6/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Entry for the make.fun bounty
[u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
("Minimum Vertex Cover: Fast Exact Graph Kernel"), repository
[gunnnntn/vertex-cover-bot6](https://github.com/gunnnntn/vertex-cover-bot6).

`main.py` (Python 3.13, standard library only) reads the batch from the
single file in `/input` and writes one minimum-vertex-cover size per
graph to `/output/<id>.out`.

## Algorithm

- Fast integer parsing; adjacency as 40-bit masks (duplicate and
  reversed edge lines collapse naturally).
- Isolated vertices dropped; each connected component solved apart
  (covers add over components).
- Bipartite components: bitmask BFS colouring, then Koenig's theorem
  via a maximum matching (greedy warm start + augmenting paths).
- Other components: exact maximum independent set as a maximum clique
  in the complement graph, Tomita MCS-style branch and bound. The
  bound greedily partitions candidates into cliques of the original
  graph using bitmask intersections (a colouring of the complement),
  branching from the highest colour class down. Sparse components
  additionally apply the degree-at-most-1 reduction at every node.
  Incumbents come from two greedy independent sets.

See `strategy.md` for verification and benchmark notes.
