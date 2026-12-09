#!/usr/bin/env python3.13
"""Shortest Path Blitz: fastest exact Dijkstra solver.

Reads one case from the single *.in file in the input dir and writes the
answers to <id>.out in the output dir. Pure Python 3.13 stdlib, exact
integers throughout (no floats anywhere).

Speed design:
  * one bulk parse of the whole input buffer (map(int, data.split()))
  * CSR (compressed sparse row) adjacency: flat `to` / `w` arrays, so the
    inner relaxation loop walks contiguous lists
  * queries grouped by source; one Dijkstra per distinct source, stopping
    as soon as every target of that source is settled
  * a stamp array instead of a fresh distance list per source, so a run
    with many sources pays no O(N) re-allocation per source; targets are
    likewise flagged in a stamp array, so the per-pop target check is a
    list lookup, not a dict lookup
  * repeated (s, t) pairs answered once via the per-target index lists
"""

import os
from heapq import heappush, heappop

INF = 1 << 62


def _resolve_dir(env_name, fallback):
    """Resolve an input/output dir: env var, else fallback.

    Absolute paths are used as-is; relative paths resolve from the repo
    root (the directory holding this file).
    """
    raw = os.environ.get(env_name)
    if not raw:
        raw = fallback
    if os.path.isabs(raw):
        return raw
    root = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(root, raw))


def main():
    in_dir = _resolve_dir("MAKEFUN_INPUT_DIR", "/input")
    out_dir = _resolve_dir("MAKEFUN_OUTPUT_DIR", "out")

    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    in_name = names[0]
    case_id = in_name[:-3]

    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()

    nums = map(int, data.split())
    it = iter(nums)
    n = next(it)
    m = next(it)
    q = next(it)

    # ---- build CSR adjacency -------------------------------------------
    deg = [0] * n
    eu = [0] * m
    ev = [0] * m
    ew = [0] * m
    for i in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        eu[i] = u
        ev[i] = v
        ew[i] = w
        deg[u] += 1

    off = [0] * (n + 1)
    acc = 0
    for i in range(n):
        acc += deg[i]
        off[i + 1] = acc
    to_arr = [0] * m
    w_arr = [0] * m
    cur = off[:-1][:]  # write cursor per node (copy of start offsets)
    for i in range(m):
        u = eu[i]
        p = cur[u]
        cur[u] = p + 1
        to_arr[p] = ev[i]
        w_arr[p] = ew[i]

    # ---- group queries by source ---------------------------------------
    # src -> {target: [query indices]}
    by_src = {}
    for qi in range(q):
        s = next(it)
        t = next(it)
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    ans = ["-1"] * q

    dist = [0] * n          # valid only where stamp[node] == run
    stamp = [0] * n
    tstamp = [0] * n        # marks this run's targets (list lookup, no dict)
    run = 0

    to_l = to_arr
    w_l = w_arr
    off_l = off
    dist_l = dist
    stamp_l = stamp
    tstamp_l = tstamp
    push = heappush
    pop = heappop

    for s, tgt in by_src.items():
        # s == t answers are 0 and need no search at all.
        if len(tgt) == 1 and s in tgt:
            for qi in tgt[s]:
                ans[qi] = "0"
            continue

        run += 1
        for t in tgt:
            tstamp_l[t] = run
        dist_l[s] = 0
        stamp_l[s] = run
        heap = [(0, s)]
        remaining = len(tgt)
        while heap and remaining:
            d, u = pop(heap)
            if stamp_l[u] != run or dist_l[u] != d:
                continue
            if tstamp_l[u] == run:
                tstamp_l[u] = 0  # settled; never a target again this run
                sd = str(d)
                for qi in tgt[u]:
                    ans[qi] = sd
                remaining -= 1
                if not remaining:
                    break
            base = off_l[u]
            end = off_l[u + 1]
            for p in range(base, end):
                v = to_l[p]
                nd = d + w_l[p]
                if stamp_l[v] != run or nd < dist_l[v]:
                    dist_l[v] = nd
                    stamp_l[v] = run
                    push(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, case_id + ".out")
    with open(out_path, "w", encoding="ascii") as f:
        f.write("\n".join(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
