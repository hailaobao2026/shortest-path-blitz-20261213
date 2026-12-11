import os
from heapq import heappop, heappush
from itertools import islice

INF = 1 << 62


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    it = map(int, data.split())
    n = next(it)
    m = next(it)
    q = next(it)
    answers = [-1] * q

    if m == 0:
        for i, (s, t) in enumerate(zip(it, it)):
            if s == t:
                answers[i] = 0
    else:
        # Node ids fit in `shift` bits, so an edge (v, w) packs into one
        # int (w << shift) | v and a heap entry (d, u) into (d << shift) | u.
        shift = max(1, (n - 1).bit_length())
        mask = (1 << shift) - 1
        adj = [[] for _ in range(n)]
        edges = islice(it, 3 * m)
        for u, v, w in zip(edges, edges, edges):
            if u != v:
                adj[u].append((w << shift) | v)

        # Group query indices by source, then by target (repeats share work).
        by_source = {}
        for i, (s, t) in enumerate(zip(it, it)):
            targets = by_source.get(s)
            if targets is None:
                by_source[s] = {t: [i]}
            else:
                lst = targets.get(t)
                if lst is None:
                    targets[t] = [i]
                else:
                    lst.append(i)

        # Fresh distance lists are cheapest for a few sources; with many
        # sources, reuse one list and reset only the nodes a search touched.
        reuse = len(by_source) * n > 3_000_000
        dist = [INF] * n
        mark = [0] * n
        stamp = 0
        for s, targets in by_source.items():
            if not reuse:
                dist = [INF] * n
            # Stop once every target is settled, but only when the target
            # set is small enough that checking beats exploring on.
            early = len(targets) <= 2048
            left = len(targets)
            if early:
                stamp += 1
                for t in targets:
                    mark[t] = stamp
            touched = [s]
            dist[s] = 0
            heap = [s]
            while heap:
                key = heappop(heap)
                d = key >> shift
                u = key & mask
                if d != dist[u]:
                    continue
                if early and mark[u] == stamp:
                    left -= 1
                    if not left:
                        break
                for code in adj[u]:
                    nd = d + (code >> shift)
                    v = code & mask
                    if nd < dist[v]:
                        if reuse and dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        heappush(heap, (nd << shift) | v)
            for t, idxs in targets.items():
                dt = dist[t]
                if dt != INF:
                    for i in idxs:
                        answers[i] = dt
            if reuse:
                for v in touched:
                    dist[v] = INF

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(map(str, answers)))
        f.write("\n")


if __name__ == "__main__":
    main()
