# Shortest Path Blitz — Fastest Solver

[![Shortest Path Blitz](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/competitions/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/pumagin/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/competitions/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/pumagin/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/competitions/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast, exact shortest-path solver for the make.fun competition
**Shortest Path Blitz: Fastest Solver Wins**.

## How it works

`main.py` (Python 3.13, standard library only) reads one case from the
single `*.in` file in the input directory and writes one answer per query
to `<id>.out` in the output directory.

- **One bulk parse** of the whole input buffer (`map(int, data.split())`).
- **CSR adjacency**: flat `to` / `w` arrays, so the inner relaxation loop
  walks contiguous memory.
- **One Dijkstra per distinct source**, with queries grouped by source, so
  repeated `(s, t)` pairs are answered once.
- **Early stop**: each run ends as soon as every target of that source is
  settled — it never searches past the last answer it needs.
- **Stamp array** instead of a fresh distance list per source, so runs with
  many sources pay no O(N) re-allocation per source.
- **Exact integers throughout** — no floats anywhere, so answers past 2^53
  (up to ~10^16) stay exact. Weight-0 edges and 0-cycles are handled, and
  parallel edges are all kept (the lightest wins naturally).

Input/output directories come from `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` (defaults `/input` and `./out`); relative paths
resolve from the repository root.

## Run locally

```sh
MAKEFUN_INPUT_DIR=examples/input MAKEFUN_OUTPUT_DIR=out python3.13 main.py
```

## License

MIT — see [LICENSE](LICENSE).

---

Referral code: `z9221bm1`
