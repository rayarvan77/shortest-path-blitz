"""Shortest Path Blitz: Fastest Solver Wins.

Reads one case from /input/<id>.in and writes its answers to
/output/<id>.out. Python 3.13 standard library only, no network,
fully deterministic: the same input always yields the same bytes.

Method: Dijkstra's algorithm with a binary heap, once per distinct
query source, stopping as soon as every target asked from that
source has been settled. Queries are grouped by source first, so
a source shared by many queries is searched once, and a repeated
(s, t) pair is answered from the same search. All arithmetic is
exact Python integers: path totals on the hidden tests pass 2**53,
so no float ever touches a weight.
"""

import os
import sys
from heapq import heappop, heappush

# A path holds at most N-1 edges of at most 10**12, so no true
# total reaches 2**62; using it as infinity can never collide
# with a real distance, unlike the 10**9 or 2**31-1 sentinels the
# brief warns about.
INF = 1 << 62


def find_case():
    """The single .in file in /input, and its id."""
    names = sorted(os.listdir("/input"))
    for name in names:
        if name.endswith(".in"):
            return os.path.join("/input", name), name[:-3]
    raise SystemExit("no .in case file in /input")


def read_case(path):
    """Parse N, M, Q, then M edges and Q queries, as ints."""
    with open(path, "rb") as handle:
        tokens = handle.read().split()
    numbers = list(map(int, tokens))
    n, m, q = numbers[0], numbers[1], numbers[2]
    pos = 3
    edges = numbers[pos:pos + 3 * m]
    pos += 3 * m
    queries = numbers[pos:pos + 2 * q]
    return n, m, q, edges, queries


def build_graph(n, m, edges):
    """Adjacency lists of (neighbour, weight); self-loops dropped.

    A self-loop can never shorten a path: leaving a node and
    coming straight back only adds a non-negative weight. Parallel
    edges are kept as-is; Dijkstra picks the lightest use of each.
    """
    adj = [[] for _ in range(n)]
    for i in range(m):
        u = edges[3 * i]
        v = edges[3 * i + 1]
        w = edges[3 * i + 2]
        if u != v:
            adj[u].append((v, w))
    return adj


def solve(n, m, q, edges, queries):
    """Answer every query in input order."""
    adj = build_graph(n, m, edges)
    # Group query indexes by source so each source is searched once.
    by_source = {}
    for qi in range(q):
        s = queries[2 * qi]
        t = queries[2 * qi + 1]
        by_source.setdefault(s, []).append((qi, t))
    answers = [-1] * q
    for source, items in by_source.items():
        # Distinct targets asked from this source.
        targets = {t for _, t in items}
        dist = [INF] * n
        dist[source] = 0
        heap = [(0, source)]
        push = heappush
        pop = heappop
        settled = {}
        remaining = set(targets)
        if source in remaining:
            settled[source] = 0
            remaining.discard(source)
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            # Settle here, at pop time: the first pop of a node is
            # its final distance. Recording on first reach instead
            # would be wrong whenever a heavier edge reaches a node
            # before its best path does.
            if u in remaining:
                settled[u] = d
                remaining.discard(u)
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        for qi, t in items:
            answers[qi] = settled.get(t, -1)
    return answers


def main():
    in_path, case_id = find_case()
    n, m, q, edges, queries = read_case(in_path)
    answers = solve(n, m, q, edges, queries)
    os.makedirs("/output", exist_ok=True)
    out_path = os.path.join("/output", case_id + ".out")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(str(a) for a in answers))
        if answers:
            handle.write("\n")


if __name__ == "__main__":
    main()
