# DOSSIER — Minimum Spanning Tree Blitz

Competition: `u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`
($2, top 10, free, closes 2026-12-16T01:00Z). Entrypoint `main.py`,
Python 3.13 stdlib only. Reads `/input/<id>.in`, writes
`/output/<id>.out`. Per kit RULES: n ≤ 50,000, m ≤ 100,000,
0 ≤ w < 2^62 (no negative weights), loops and parallel edges allowed,
answer may exceed 2^63, 8 hidden tests, caps 1.05–1.28 s per test.
Hidden shapes (from kit): dense complete 390 vertices / 77,865 edges
with one vertex on only the heaviest 1% of weights; equal weights
1–3 (27,720 / 87,120); long chain 49,800; star 39,600; disconnected
by one isolated vertex (21,120 / 60,720); loops + repeated edges with
weights in 2^53–2^54 (17,160 / 55,474); zeros and near-2^62 giants
(21,120 / 60,720); disconnected two components on 49,800 vertices.

## Approach

1. Parse: translate space/LF to commas, parse the file as one JSON
   array with CPython's C scanner (`_json.make_scanner`, the engine
   behind `json.loads` without the package import cost). Exact ints.
   Fallback to `list(map(int, data.split()))` on any exception.
   Measured parse: ~13–21 ms vs ~27–47 ms for split+int on
   practice/dense/equal/sparse shapes (local, throttled CPU);
   importing `json` itself cost ~20 ms locally, which is why the
   scanner is used directly (`_json` import ~0.3 ms).
2. Pack edges as `(w << 32) | (u << 16) | v` in one comprehension
   over strided slices, then built-in sort. Packed build+sort beat
   `(w, u, v)` tuples and 2-tuples by ~1.5–1.8×; a length-prefixed
   byte-weight tuple variant and an operator-map packing variant
   were both slower and dropped.
3. Kruskal scan, union-find inlined (path halving, union by size),
   early stop at n−1 taken edges. `m < n−1` short-circuits to −1;
   n = 1 answers 0. Loops (u == v) self-reject in the find step.
4. Dense filter: if m > 12n, when taken reaches n−33 and again
   n−5, filter the edge list to inter-component edges via list
   comprehension and resume. Exact because every already-scanned
   edge is internal to a component by then. On a faithful
   dense-hidden simulation this saved ~7–12 ms of ~100 ms; a Prim
   O(n²) adjacency-matrix variant was slower (matrix build loop)
   and dropped.

## Correctness

- All 7 kit examples exact, including practice
  (16852277187083699135348) and the loops/giants example
  (13844065254536904701, past 2^63).
- Differential test vs an independent reference Kruskal:
  1,406 graphs — sparse random, dense complete, equal/tiny weights,
  disconnected (incl. isolated vertex), loops + duplicates with
  weights 0 / 2^62−1 / 2^53–2^54 band, chain and star shapes,
  dense-filter path (m > 12n, heavy last vertex), single vertex,
  no edges. All matched.
- Double run through the real `/input` → `/output` path
  (bind-mounted namespace): byte-identical output, md5
  b5cb844fa26e386d6c02dfcd72072d8b on the practice case.

## Benchmarks (local throttled CPU, best of 9 interleaved, process_time)

Baseline = plain reference-style Kruskal (split+int iterator parse,
(w,u,v) tuples, function-based find, no union by size).

| shape | baseline | entry | speedup |
|---|---|---|---|
| practice n=17600 m=50600 | 108.1 ms | 70.2 ms | 1.54× |
| dense n=390 m=77865 | 164.3 ms | 89.5 ms | 1.84× |
| equal-weights n=27720 m=87120 | 220.9 ms | 110.1 ms | 2.01× |
| chain n=49800 m=59000 | 158.3 ms | 107.2 ms | 1.48× |
| star n=39600 m=58080 | 150.7 ms | 80.0 ms | 1.88× |
| disconnected-1 n=21120 m=60720 | 162.8 ms | 96.1 ms | 1.69× |
| disconnected-2comp n=49800 m=59000 | 137.1 ms | 92.8 ms | 1.48× |
| **total** | **1102.2 ms** | **646.0 ms** | **1.71×** |

Phase split (entry, local): parse ~16–25 ms, pack ~12–21 ms,
sort ~18–36 ms, scan ~1 ms (dense, filter) to ~47 ms (sparse
disconnected, full scan) per large test. Absolute times are
inflated by local CPU throttling (a plain Python startup measures
~90 ms here); ratios are the meaningful figure. The kit states the
reference spends 1.13 s CPU over the 8 hidden tests on graders;
at ~1.7× that pace this entry projects well inside the
1.05–1.28 s per-test caps.
