import csv
import itertools
import random
from collections import defaultdict

R = random.Random(13007)
with open("expanded.csv", "w") as f, open("sampled.csv", "w") as out:
    raw = csv.writer(out)
    raw.writerow("k trial mask tour rows cost".split())
    w = csv.writer(f)
    w.writerow("k cases tours largest_rows max_degree".split())
    for k in range(3, 11):
        M = k * k
        big = 0
        mx = 0
        for trial in range(12):
            E = {
                e
                for e in itertools.combinations(range(k), 2)
                if R.random() < (trial / 11)
            }
            D = max(2, 2 * max(sum(u in e for e in E) for u in range(k)))
            Q = list(sorted(E)) + [e for e in sorted(E) if 0 in e]
            for i in range(k):
                Q.extend([(i,)] * (D - sum(i in z for z in Q)))
            q = len(Q)
            S = Q * M
            n = 2 * k - 1 + 2 * len(S)
            big = max(big, n)
            J = defaultdict(set)
            W = []
            for i in range(k):
                a = [k - 1 + i if u == i else u - int(u > i) for u in range(k)] + [
                    k - 1 + j + int(j >= i) for j in range(k - 1)
                ]
                for z in S:
                    u = len(a)
                    a.extend([u, u + 1] if i in z else [u + 1, u])
                if i == 0:
                    T = [0] + list(range(2 * k - 1, n, 2))
                    b = a.copy()
                    for j, l in zip(T, T[1:] + T[:1]):
                        a[j] = b[l]
                assert sorted(a) == list(range(n))
                W.append(a)
                for u, v in enumerate(a):
                    J[u].add(v + n)
                    J[v + n].add(u)
            V = {0}
            L = [0]
            while L:
                u = L.pop()
                L.extend(J[u] - V)
                V.update(J[u])
            assert len(V) == 2 * n and max(map(len, J.values())) <= 3
            mx = max(mx, max(map(len, J.values())))
            d = [[sum(a != b for a, b in zip(u, v)) for u in W] for v in W]
            for trial2 in range(50):
                U = R.sample(range(k), k)
                P = list(zip(U, U[1:] + U[:1]))
                h = sum(tuple(sorted(x)) in E for x in P)
                mask = sum(
                    1 << j
                    for j, e in enumerate(itertools.combinations(range(k), 2))
                    if e in E
                )
                raw.writerow(
                    [
                        k,
                        trial,
                        mask,
                        " ".join(map(str, U)),
                        n,
                        sum(d[u][v] for u, v in P),
                    ]
                )
                assert sum(d[u][v] for u, v in P) == sum(
                    2 * abs(u - v) + 1 for u, v in P
                ) + M * (4 * D * (k - 1) + 2 * q - 4 * h)
        w.writerow([k, 12, 600, big, mx])
