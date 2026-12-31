"""Expand all replicated blocks before excluding the prescribed solution."""

from itertools import combinations
from random import Random
from collections import Counter
import csv
from challenge import exclude
from transfer import states, matrix


def probe(k, G, m):
    P, q = states(k, G, m)
    size = len(P[0])
    R = [("L" if j < k else "X", j) for j in range(size)]
    C = [("L" if j < k - 1 else "X", j) for j in range(size)]
    if m == k**3:
        D, base = matrix(k, G)
        assert base * m == q
        for (i, j), d in D.items():
            assert sum(x != y for x, y in zip(P[i], P[j])) == d
    return exclude(k, R, C, [dict(zip(R, [C[j] for j in row])) for row in P], False, 1)


if __name__ == "__main__":
    r = Random(19001)
    with open("uniqueness.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("k mask copies rows weighted_status".split())
        for k in range(3, 7):
            edges = list(combinations(range(k), 2))
            masks = [
                x
                for x in range(1 << len(edges))
                if max(
                    Counter(
                        v for j, e in enumerate(edges) if x >> j & 1 for v in e
                    ).values(),
                    default=0,
                )
                <= 3
            ]
            for mask in masks if k < 5 else sorted(r.sample(masks, 10)):
                G = {e for j, e in enumerate(edges) if mask >> j & 1}
                for m in (1, k**3):
                    size, status = probe(k, G, m)
                    w.writerow([k, mask, m, size, status])
                    f.flush()
