"""Exact single-source shortest paths, grouped by query source.

Queries sharing a source share one Dijkstra run, which stops as soon
as every target asked from that source has been settled.

Reads one case from /input/<id>.in and writes /output/<id>.out.
Falls back to stdin/stdout when /input holds no case file.
Edge weights are non-negative integers (possibly huge); answers are
exact Python integers, -1 when the target is unreachable.
"""

import os
import sys
from heapq import heappop, heappush


def solve_case(data: bytes) -> str:
    nums = list(map(int, data.split()))
    if len(nums) < 3:
        return ""
    n, m, q = nums[0], nums[1], nums[2]
    pos = 3
    adj = {}
    for _ in range(m):
        if pos + 2 >= len(nums):
            break
        u, v, w = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        bucket = adj.get(u)
        if bucket is None:
            adj[u] = [(v, w)]
        else:
            bucket.append((v, w))

    queries = []
    by_source = {}
    for i in range(q):
        if pos + 1 >= len(nums):
            break
        s, t = nums[pos], nums[pos + 1]
        pos += 2
        queries.append((s, t))
        group = by_source.get(s)
        if group is None:
            by_source[s] = {t}
        else:
            group.add(t)

    # One Dijkstra run per distinct source, never one per query.
    answers = {}
    for source, targets in by_source.items():
        remaining = set(targets)
        dist = {source: 0}
        heap = [(0, source)]
        settled = {}
        while heap and remaining:
            d, u = heappop(heap)
            if d != dist.get(u):
                continue
            if u in remaining:
                settled[u] = d
                remaining.discard(u)
                if not remaining:
                    break
            for v, w in adj.get(u, ()):
                nd = d + w
                old = dist.get(v)
                if old is None or nd < old:
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for t in targets:
            answers[(source, t)] = settled.get(t, -1)

    return "\n".join(str(answers[(s, t)]) for s, t in queries) + "\n"


def main() -> None:
    case = None
    if os.path.isdir("/input"):
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                case = name
                break
    if case is None:
        sys.stdout.write(solve_case(sys.stdin.buffer.read()))
        return
    with open(os.path.join("/input", case), "rb") as fh:
        result = solve_case(fh.read())
    os.makedirs("/output", exist_ok=True)
    out_name = case[:-3] + ".out" if case.endswith(".in") else case + ".out"
    with open(os.path.join("/output", out_name), "w", encoding="utf-8") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
