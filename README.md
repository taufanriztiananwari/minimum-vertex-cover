[![make.fun bounty](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) [![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/taufanriztiananwari/minimum-vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) [![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/taufanriztiananwari/minimum-vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover — Fast Exact Graph Kernel

Exact minimum vertex cover solver for batches of undirected graphs
(T <= 64 graphs, N <= 40 vertices each), written in pure Python
(standard library only, no network). Built for the make.fun bounty
"Minimum Vertex Cover: Fast Exact Graph Kernel":
https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

## Usage

```bash
python3 main.py < sample.txt
```

Input: first line `T`, then per graph a line `N M` followed by `M` lines
`u v`. Output: `T` lines, the exact minimum vertex cover size per graph.

If `/input/*.in` files exist, each is processed to `/output/<id>.out`
instead of using stdin/stdout.

## Method

- Adjacency as Python `int` bitmasks; an induced subgraph is one mask.
- Split into connected components.
- Bipartite components: exact answer via König's theorem (maximum matching).
- Otherwise branch-and-bound with kernel reductions (isolated vertex,
  leaf, degree-2 triangle), branching on a maximum-degree vertex, and
  memoisation on the vertex mask.
- Single-pass fast integer parsing of the input bytes.

## Verification

`qa_test.py` checks the official sample, 750 random small graphs against
brute force (0 mismatches), known-answer edge cases (K40, paths, cycles,
star, K20,20, grid, Petersen, disconnected components, T=64), and
benchmarks maximum-size batches (64 graphs, N=40) across random densities
and regular graphs — all well under a second.

## License

MIT — see `LICENSE`.
