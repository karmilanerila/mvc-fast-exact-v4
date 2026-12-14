# Minimum Vertex Cover — Fast Exact Graph Kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/karmilanerila/mvc-fast-exact-v4/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/karmilanerila/mvc-fast-exact-v4/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 undirected
graphs (N <= 40), in pure Python 3 standard library.

## Approach

The cover size is `n - alpha`, where `alpha` is the maximum independent
set size. Per graph:

- Kernel reductions: isolated vertices are always taken; a leaf can
  always be taken (swap argument), removing the leaf and its neighbour.
- Multi-seed greedy lower bound: degree-order greedy plus rotations of
  that order as extra seeds.
- Colour-cutoff MCS branch and bound: maximum independent set viewed as
  maximum clique in the complement graph. Greedy colour classes of the
  complement (cliques in the original graph) give the cutoff bound;
  candidate sets stay as bitmasks over the original labels (no remap),
  so each child candidate set is a single AND operation.
- Sparse/small dispatch: when the colour bound is weak (small kernel or
  low average degree), a maximum-degree branch with degree 0/1 and
  triangle degree-2 reductions is cheaper per node.

## Usage

The program reads the single `.in` file from `MAKEFUN_INPUT_DIR`
(default `/input`) and writes the matching `.out` file to
`MAKEFUN_OUTPUT_DIR` (default `/output`), one integer per graph.

Input: line 1 is `T`; each graph is a line `N M` followed by `M` edge
lines `u v`. Duplicate edges are treated as one edge.

## License

MIT — see `LICENSE`.

https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?ref=h379tqrk
