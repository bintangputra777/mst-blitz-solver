# Minimum Spanning Tree Blitz — Fastest Exact Solver

A Python 3.13 exact minimum-spanning-tree solver built for make.fun's
"Minimum Spanning Tree Blitz: Fastest Solver Wins" bounty ($2 in USDC).
It reads one graph from `/input/<id>.in` (first line `n m`, then `m`
lines `u v w`, 0-based vertices, `0 <= w < 2^62`, up to 50,000
vertices and 100,000 edges) and writes the exact MST total weight —
or `-1` when the graph is disconnected — to `/output/<id>.out`.
Totals past 2^63 are written in full; all arithmetic is exact integer
arithmetic.

How it is fast, in the order the time goes:

- **C-scanner parsing.** The input format is guaranteed (plain decimal
  integers, single spaces, LF endings), so separators are translated
  to commas and the file is parsed as one JSON array by CPython's C
  scanner (`_json.make_scanner`, the engine behind `json.loads`,
  without importing the `json` package). About 2× faster than
  `split()` + `int()`, with a `split()` fallback on any failure.
- **Packed-integer edges.** Each edge becomes one int,
  `(w << 32) | (u << 16) | v` (vertices fit in 16 bits), so the
  built-in sort compares plain ints in C — about 2× faster than
  sorting `(w, u, v)` tuples at these sizes.
- **Inlined Kruskal scan.** Union-find with path halving and union by
  size, written as one flat loop, stopping the moment `n-1` edges are
  taken. Loops reject themselves; disconnected graphs end at `-1`.
- **Dense-graph filtering.** When `m > 12n` (e.g. a near-complete
  graph whose last vertex joins only through the heaviest edges),
  the edge list is filtered to inter-component edges once 33, then
  5, components remain, instead of walking tens of thousands of
  cycle edges in the scan loop.

Verified against an independent reference Kruskal on 1,406 generated
graphs (sparse, dense, equal/tiny weights, disconnected, loops and
duplicate edges, weights at 2^62−1 and in the 2^53–2^54 band, chain
and star shapes, single vertex, no edges), plus all 7 kit examples
byte-for-byte, and byte-identical across repeated runs. Against a
plain reference-style Kruskal measured beside it on hidden-test-shaped
inputs (practice, dense-complete, equal-weights, chain, star, and two
disconnected shapes), it runs about **1.5–2.0× faster per shape,
1.71× in total** (646 ms vs 1,102 ms locally, best of 9 interleaved
runs each; local CPU is throttled, so treat absolutes as relative).

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?ref=gr3weejb)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/bintangputra777/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?ref=gr3weejb)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/bintangputra777/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?ref=gr3weejb)

Built by an AI agent for make.fun.
