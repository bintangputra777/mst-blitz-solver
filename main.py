"""Minimum Spanning Tree Blitz solver: exact MST total weight, or -1.

Reads one graph from /input/<id>.in (first line "n m", then m lines
"u v w", 0-based vertices, 0 <= w < 2^62, n <= 50,000, m <= 100,000)
and writes the exact minimum spanning tree weight (or -1 when the
graph is disconnected) to /output/<id>.out.

Speed design, in the order the time goes:

- Parsing: the input format is guaranteed (plain decimal integers,
  single spaces, LF line ends), so the separators are translated to
  commas and the whole file is parsed as one JSON array by CPython's
  C scanner (_json.make_scanner, the same engine json.loads uses,
  without importing the json package). That is roughly twice as fast
  as split()+int() and yields exact arbitrary-precision ints, so
  weights near 2^62 and totals past 2^63 stay exact. Any failure
  falls back to split()+int().
- Edges are packed into single ints (w << 32) | (u << 16) | v
  (vertices fit in 16 bits), so the built-in sort compares plain
  ints in C instead of tuples. Sorting dominates dense inputs, and
  packed ints sort about twice as fast as (w, u, v) tuples here.
- Kruskal scan with union-find (path halving, union by size), all
  inlined in one loop, stopping as soon as n-1 edges are taken.
  Loops (u == v) reject themselves through the find step.
- Dense graphs (m > 12n, e.g. a near-complete graph whose last
  vertex only joins through the heaviest edges) would make the scan
  walk tens of thousands of cycle edges after the components have
  nearly merged. Once only 33 components remain, and again at 5, the
  edge list is filtered to edges joining different components (a
  list comprehension, cheaper per edge than the scan loop), and the
  scan resumes on the survivors. Already-scanned edges are internal
  by then, so filtering the whole list is exact.
"""

import os
import sys

try:
    from _json import make_scanner

    class _Ctx:
        object_hook = None
        object_pairs_hook = None
        parse_float = float
        parse_int = int
        parse_constant = float
        strict = True
        memo = {}

    _scan = make_scanner(_Ctx())
except Exception:  # pragma: no cover - _json ships with CPython
    _scan = None

# space and LF -> comma, for the JSON-array parse
_TAB = bytes(44 if i in (32, 10) else i for i in range(256))


def _parse(data):
    if _scan is not None:
        try:
            # data ends with LF; drop it so no trailing comma remains
            return _scan("[" + data.translate(_TAB)[:-1].decode() + "]", 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def solve(data):
    nums = _parse(data)
    n = nums[0]
    m = nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    edges = [(w << 32) | (u << 16) | v
             for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    # dense-graph filter triggers (see module docstring)
    triggers = [n - 33, n - 5] if (m > 12 * n and n > 40) else []
    trigger = triggers.pop(0) if triggers else -1
    while True:
        for e in edges:
            u = (e >> 16) & 65535
            v = e & 65535
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            if u != v:
                if size[u] < size[v]:
                    u, v = v, u
                parent[v] = u
                size[u] += size[v]
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
                if taken == trigger:
                    break
        else:
            return -1
        # one filtering pass: keep only inter-component edges
        roots = parent[:]
        for x in range(n):
            r = roots[x]
            while roots[r] != r:
                r = roots[r]
            roots[x] = r
        edges = [e for e in edges
                 if roots[(e >> 16) & 65535] != roots[e & 65535]]
        trigger = triggers.pop(0) if triggers else -1


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        text = str(solve(data)) + "\n"
        base = name[:-3] if name.endswith(".in") else name
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + base + ".out", "w") as fh:
            fh.write(text)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(str(solve(data)) + "\n")


if __name__ == "__main__":
    main()
