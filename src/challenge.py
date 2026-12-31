from ortools.sat.python import cp_model as cp
from itertools import combinations
from collections import Counter, defaultdict
import random
import csv


def build(k, E):
    h = 2 * k - 1
    B = []
    cnt = Counter()
    for x, y in combinations(range(k), 2):
        for _ in range((y - x + int((x, y) in E)) * (2 if x == 0 else 1)):
            B.append({x, y})
            cnt.update([x, y])
    D = max(cnt.values())
    for i in range(k):
        B.extend([{i}] * (D - cnt[i]))
    # Left/right chains are incident pairs of vertex and edge positions.
    rows = (
        [("L", j) for j in range(h)]
        + [("R", j) for j in range(h - 1)]
        + [("B", j) for j in range(2 * len(B))]
    )
    C = (
        [("L", j) for j in range(h - 1)]
        + [("R", j) for j in range(h)]
        + [("B", j) for j in range(2 * len(B))]
    )
    P = []
    for i in range(k):
        A = {}
        for j in range(h - 1):
            t = j + (j >= 2 * i)
            A["L", t] = ("L", j)
            A["R", j] = ("R", t)
        A["L", 2 * i] = ("R", 2 * i)
        for j, z in enumerate(B):
            for b in (0, 1):
                A["B", 2 * j + b] = ("B", 2 * j + (b ^ (i not in z)))
        if i == 0:
            prev = ("L", 0)
            end = A[prev]
            for j in range(len(B)):
                cur = ("B", 2 * j)
                A[prev] = A[cur]
                prev = cur
            A[prev] = end
        assert set(A) == set(rows) and set(A.values()) == set(C)
        P.append(A)
    for i, j in combinations(range(k), 2):
        cost = sum(P[i][a] != P[j][a] for a in rows)
        assert cost == 1 + (4 * D if i else len(B) + 2 * D) - 4 * ((i, j) in E)
    return rows, C, P, D, len(B)


def attack(k, E, uniform, report=False):
    R, C, P, D, q = build(k, E)
    result = exclude(k, R, C, P, uniform, 2)
    return result if report else result[0]


def exclude(k, R, C, P, uniform, spacing):
    W = [
        1 if uniform else 10 * k**3 + (2 * k * k + 1) * t + t * t
        for t in range(1, k + 1)
    ]
    H = Counter()
    for w, p in zip(W, P):
        for a, b in p.items():
            H[a, b] += w
    L = defaultdict(list)
    T = defaultdict(list)
    for a, b in H:
        L[a].append(b)
        T[b].append(a)
    assert max(map(len, [*L.values(), *T.values()])) <= 3
    S = set()
    stack = R[:1]
    while stack:
        a = stack.pop()
        if a in S:
            continue
        S.add(a)
        for b in L[a]:
            stack.extend(T[b])
    assert S == set(R)
    exits = [(a, b) for a, b in H if a[0] == "L" and b[0] != "L"]
    assert len(exits) == k
    model = cp.CpModel()
    X = {(t, a, b): model.new_bool_var("") for t in range(k) for a, b in H}
    for t in range(k):
        for a in R:
            model.add_exactly_one(X[t, a, b] for b in L[a])
        for b in C:
            model.add_exactly_one(X[t, a, b] for a in T[b])
        a = ("L", spacing * t)
        model.add(X[t, a, P[t][a]] == 1)
    for a, b in H:
        model.add(sum(W[t] * X[t, a, b] for t in range(k)) == H[a, b])
    model.add_bool_or(~X[t, a, b] for t in range(k) for a, b in P[t].items())
    s = cp.CpSolver()
    s.parameters.num_search_workers = 1
    st = s.solve(model)
    assert st == (cp.OPTIMAL if uniform else cp.INFEASIBLE)
    if uniform:
        Q = [{a: b for a, b in H if s.value(X[t, a, b])} for t in range(k)]
        assert all(len(set(p.values())) == len(R) for p in Q) and Q != P
        assert Counter(e for p in Q for e in p.items()) == H
    return len(R), s.status_name(st)


if __name__ == "__main__":
    r = random.Random(1505)
    with open("hardness.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(
            "k trial mask rows weighted_status uniform_status forced uniform_alternative".split()
        )
        for k in range(3, 11):
            U = list(combinations(range(k), 2))
            for t in range(1 << len(U) if k <= 4 else 12):
                E = {
                    e
                    for j, e in enumerate(U)
                    if (t >> j & 1 if k <= 4 else r.random() < t / 11)
                }
                n, weighted = attack(k, E, False, True)
                size, control = attack(k, E, True, True)
                assert size == n
                w.writerow(
                    [
                        k,
                        t,
                        sum(1 << j for j, e in enumerate(U) if e in E),
                        n,
                        weighted,
                        control,
                        int(weighted == "INFEASIBLE"),
                        int(control == "OPTIMAL"),
                    ]
                )
                f.flush()
