from itertools import combinations, permutations
import csv


def verify(k, G):
    D = 2 * max([1] + [sum(i in a for a in G) for i in range(k)])
    Q = [e for e in G for _ in range(1 + (0 in e))]
    Q.extend((i,) for i in range(k) for _ in range(D - sum(i in a for a in list(Q))))
    n = 2 * k - 1 + 2 * len(Q)
    X = []
    for i in range(k):
        # k left rows, k-1 private columns, k output columns with k-1 rows
        a = [k - 1 + i if u == i else u - int(u > i) for u in range(k)] + [
            k - 1 + v + int(v >= i) for v in range(k - 1)
        ]
        for E in Q:
            u = len(a)
            a.extend([u, u + 1] if i in E else [u + 1, u])
        if i == 0:
            r = [0] + list(range(2 * k - 1, n, 2))
            b = [a[j] for j in r]
            for z, h in zip(r, b[1:] + b[:1]):
                a[z] = h
        assert sorted(a) == list(range(n))
        X.append(a)
    adj = [set() for _ in range(n * 2)]
    for a in X:
        for u, v in enumerate(a):
            adj[u].add(v + n)
            adj[v + n].add(u)
    assert max(map(len, adj)) <= 3
    seen = {0}
    st = [0]
    while st:
        u = st.pop()
        for v in adj[u] - seen:
            st.append(v)
            seen.add(v)
    assert len(seen) == 2 * n
    W = [10 * k**3 + (2 * k * k + 1) * i + i * i for i in range(1, k + 1)]
    from collections import Counter

    H = Counter(sum(w for j, w in enumerate(W) if s >> j & 1) for s in range(1 << k))
    assert H[W[0]] == 1 and all(H[sum(W[i] for i in E)] == 1 for E in Q)
    # Replicating the blocks M times multiplies only their changed-row counts.
    M = k * k
    d = {}
    B = 4 * D * (k - 1) + 2 * len(Q)
    for i, j in combinations(range(k), 2):
        c = [int(u != v) for u, v in zip(X[i], X[j])]
        assert sum(c[: 2 * k - 1]) == 2 * (j - i) + 1
        d[i, j] = d[j, i] = sum(c[: 2 * k - 1]) + M * sum(c[2 * k - 1 :])
    return d, B


with open("degree.csv", "w") as f, open("graphs.csv", "w") as out:
    raw = csv.writer(out)
    raw.writerow("k mask optimum max_adjacencies".split())
    w = csv.writer(f)
    w.writerow("k graphs tours corrections min_margin".split())
    for k in range(3, 7):
        E = list(combinations(range(k), 2))
        T = [
            list(zip((0,) + a, a + (0,)))
            for a in permutations(range(1, k))
            if a[0] < a[-1]
        ]
        fail = 0
        gap = []
        for u in range(1 << len(E)):
            G = {a for j, a in enumerate(E) if u >> j & 1}
            d, B = verify(k, G)
            S = []
            for path in T:
                h = sum((min(x, y), max(x, y)) in G for x, y in path)
                R = sum(2 * abs(x - y) + 1 for x, y in path)
                c = sum(d[a] for a in path)
                assert c == R + k * k * (B - 4 * h)
                S.append((c, h, R + B - 4 * h))
            a = min(S)
            raw.writerow([k, u, a[0], a[1]])
            assert a[1] == max(b for c, b, r in S)
            mn = min(x[2] for x in S)
            fail += min(b for c, b, r in S if r == mn) < a[1]
            gap.extend(c - a[0] for c, b, r in S if b < a[1])
        w.writerow([k, u + 1, (u + 1) * len(T), fail, min(gap, default="")])
        f.flush()
