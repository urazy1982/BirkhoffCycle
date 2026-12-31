"""Direct row-distance audit for the tighter subcubic source reduction."""

from itertools import combinations, permutations
from collections import Counter
import csv


def states(n, edges, copies=1):
    blocks = []
    for u, v in sorted(edges):
        blocks.extend([(u, v)] * (1 + (u == 0)))
    hit = Counter(i for block in blocks for i in block)
    for i in range(n):
        d = 6 if i == 0 else 4
        assert hit[i] <= d
        blocks.extend([(i,)] * (d - hit[i]))
    blocks *= copies
    P = []
    for i in range(n):
        row = [n - 1 + i if i == u else u - (u > i) for u in range(n)]
        row.extend(n - 1 + j + (j >= i) for j in range(n - 1))
        for S in blocks:
            a = len(row)
            row.extend([a, a + 1] if i in S else [a + 1, a])
        if i == 0:
            I = [0] + list(range(2 * n - 1, len(row), 2))
            row0 = row[:]
            for u, v in zip(I, I[1:] + I[:1]):
                row[u] = row0[v]
        assert sorted(row) == list(range(len(row)))
        P.append(row)
    return P, len(blocks)


def matrix(n, edges):
    P, q = states(n, edges)
    m = n**3
    D = {}
    for a, b in permutations(range(n), 2):
        diff = [int(i != j) for i, j in zip(P[a], P[b])]
        D[a, b] = sum(diff[: 2 * n - 1]) + m * sum(diff[2 * n - 1 :])
    return D, q


def main():
    with open("transfer.csv", "w") as f, open("subcubic.csv", "w") as out:
        raw = csv.writer(out)
        raw.writerow("k mask optimum max_adjacencies".split())
        w = csv.writer(f)
        w.writerow("k graphs tours max_opt_ratio min_loss_per_step".split())
        for n in range(3, 7):
            E = list(combinations(range(n), 2))
            tours = []
            for t in permutations(range(1, n)):
                if t[0] > t[-1]:
                    continue
                v = (0,) + t
                tours.append(list(zip(v, v[1:] + v[:1])))
            count = 0
            mx = 0
            mn = 100
            for mask in range(1 << len(E)):
                G = {e for j, e in enumerate(E) if (mask >> j) & 1}
                deg = Counter(i for e in G for i in e)
                if max(deg.values(), default=0) > 3:
                    continue
                D, q = matrix(n, G)
                count += 1
                m = n**3
                assert q == 4 * n + 2 - len(G) - deg[0]
                scores = []
                for tour in tours:
                    A = sum((min(i, j), max(i, j)) in G for i, j in tour)
                    c = sum(D[e] for e in tour)
                    R = sum(1 + 2 * abs(i - j) for i, j in tour)
                    assert c == m * (16 * (n - 2) + 2 * (q + 10) - 4 * A) + R
                    assert c <= 18 * m * (2 * n - A)
                    scores.append((c, 2 * n - A))
                opt, s = min(scores)
                raw.writerow([n, mask, opt, 2 * n - s])
                assert s == min(l for c, l in scores)
                mx = max(mx, opt / (m * s))
                for c, l in scores:
                    if l > s:
                        assert c - opt >= (4 * m - 2 * n * n) * (l - s)
                        mn = min(mn, (c - opt) / (m * (l - s)))
            w.writerow([n, count, count * len(tours), mx, mn if mn != 100 else ""])
            f.flush()


if __name__ == "__main__":
    main()
