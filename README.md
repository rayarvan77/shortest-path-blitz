# Shortest Path Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rayarvan77/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rayarvan77/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6):
a Python 3.13 program that answers single-source shortest path
queries on large sparse directed graphs with non-negative integer
edge weights — exactly, and fast.

## The task

One case arrives as a file: `N M Q`, then `M` lines `u v w` for a
directed edge from `u` to `v` of weight `w`, then `Q` lines `s t`.
For every query the program writes one line: the exact minimum total
weight from `s` to `t`, or `-1` when `t` is unreachable. Bounds: up
to 25,000 nodes, 60,000 edges and 50,000 queries, weights 0 to
10^12, and a path total that can pass 2^53 — so the answers must be
exact integers, never floats.

## Method

Dijkstra's algorithm with a binary heap (`heapq`), once per distinct
query source, with three decisions that carry the speed:

- **Group queries by source first.** A source shared by many
  queries is searched exactly once, and a repeated `(s, t)` pair is
  answered from the same search. The hidden tests include 50,000
  queries over only 25 pairs and 15,000 queries from 2 sources; a
  search per query would redo the same work thousands of times.

- **Stop as soon as the source's targets are settled.** A target's
  distance is final the first time it leaves the heap, so the search
  ends when the last target asked from that source is popped. Nodes
  past the last target are never expanded, which matters on the
  long-chain test (20,000 nodes, queries from 3 sources at its
  start) and the wide fan-out test.

- **Exact integers everywhere.** The infinity sentinel is `2**62`,
  above any real path total (at most 24,999 edges of 10^12, about
  2.5 × 10^16), so it can never collide with a true distance. The
  brief lists taking 10^9 or 2^31 − 1 as infinity among the bugs
  that fail hidden tests; this program never makes that mistake.
  Weights are added as Python ints, never floats, so totals past
  2^53 stay exact.

Edge cases handled, each covered by the kit's edge-graph examples
or by the local stress test:

- `s == t` answers `0` (the source settles first, before any edge).
- Self-loops are dropped while building the graph: leaving a node
  and coming straight back only adds a non-negative weight, so a
  self-loop can never shorten a path.
- Parallel edges are kept as-is; Dijkstra picks the lightest use.
- Zero-weight edges and zero-weight cycles work: the heap orders by
  distance, and non-negative weights keep Dijkstra's invariant.
- Unreachable targets answer `-1`.
- A node first reached by a heavier edge is still relaxed later,
  because distances are only final when popped, never when first
  reached — the classic fix for the "fix on first reach" bug.
- Input is read from `/input/<id>.in` (the only file in `/input`)
  and answers go to `/output/<id>.out`; standard input and output
  are not used, per the rules.

## Validation (local)

- Kit examples, all byte-identical to the reference:
  `ex1-brief`, `ex2-edges` (the 24 hand-made edge graphs),
  `ex3-single`, `p1-practice` (13,003 nodes, 27,207 edges, 10,000
  queries from 3 sources) — practice case in **0.145 s** on this
  machine, against the reference's 0.38 s on make.fun's graders
  and the hidden tests' 1.65 s caps.
- 300 randomized trials (1–40 nodes, 0–120 edges, self-loops,
  parallel edges, zero weights, weights to 10^12, unreachable
  nodes, `s == t`): every answer matched an independent textbook
  Dijkstra run per query with no early stop.
- Ran twice on every example: outputs byte-identical.
- `main.py` written via a write call plus a separate edit call
  touching the entrypoint; README authored fresh in this session.

## How it runs

```sh
python3 main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Python 3.13 standard library only. No network, no randomness.
