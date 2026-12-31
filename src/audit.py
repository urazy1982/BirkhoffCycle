"""Direct exact-construction threshold tests and a metric TSP baseline."""

from itertools import combinations, permutations
from challenge import build
import networkx as nx
import csv


def canonical(t):
    i = t.index(0)
    t = t[i:] + t[:i]
    return min(t, t[:1] + t[:0:-1])


def unique():
    seen = {}
    with open("sampled.csv") as f:
        for r in csv.DictReader(f):
            key = r["k"], r["mask"], canonical(tuple(map(int, r["tour"].split())))
            assert seen.setdefault(key, r["cost"]) == r["cost"]
    with open("distinct.csv", "w") as f:
        w = csv.writer(f)
        w.writerow(["k", "mask", "cycle", "cost"])
        for (k, m, t), cost in seen.items():
            w.writerow([k, m, " ".join(map(str, t)), cost])
    with open("hardness.csv") as f, open("instances.csv", "w") as g:
        rows = {}
        for row in csv.DictReader(f):
            del row["trial"]
            assert rows.setdefault((row["k"], row["mask"]), row) == row
        w = csv.DictWriter(g, fieldnames=list(row))
        w.writeheader()
        w.writerows(rows.values())


def christofides(states):
    """Return a closed cycle on the indices of distinct supplied permutations."""
    k = len(states)
    if k < 3:
        return list(range(k)) + ([0] if k else [])
    graph = nx.Graph()
    graph.add_nodes_from(range(k))
    for i, j in combinations(range(k), 2):
        graph.add_edge(
            i, j, weight=sum(x != y for x, y in zip(states[i], states[j], strict=True))
        )
    return nx.approximation.christofides(graph)


def thresholds():
    with open("threshold.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("k mask threshold optimum hamiltonian christofides".split())
        for k in range(3, 7):
            pairs = list(combinations(range(k), 2))
            tours = []
            for p in permutations(range(1, k)):
                if p[0] > p[-1]:
                    continue
                t = (0,) + p
                tours.append([tuple(sorted((t[i - 1], t[i]))) for i in range(k)])
            for mask in range(1 << len(pairs)):
                edges = {e for j, e in enumerate(pairs) if mask >> j & 1}
                R, _, P, D, q = build(k, edges)
                states = [tuple(p[u] for u in R) for p in P]
                dist = {
                    (i, j): sum(x != y for x, y in zip(states[i], states[j]))
                    for i, j in pairs
                }
                opt = min(sum(dist[e] for e in t) for t in tours)
                ham = any(all(e in edges for e in t) for t in tours)
                bound = k + 4 * D * (k - 1) + 2 * q - 4 * k
                assert opt >= bound and (opt == bound) == ham
                path = christofides(states)
                assert sorted(path[:-1]) == list(range(k)) and path[-1] == path[0]
                cost = sum(dist[min(i, j), max(i, j)] for i, j in zip(path, path[1:]))
                assert 2 * cost <= 3 * opt and cost >= opt
                w.writerow([k, mask, bound, opt, int(ham), cost])


if __name__ == "__main__":
    unique()
    thresholds()
