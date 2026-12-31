import csv
import sys
import unittest
from itertools import combinations, permutations
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
import challenge
import transfer


def rows(name):
    with (root / "results" / name).open() as f:
        return list(csv.DictReader(f))


class TestSwitch(unittest.TestCase):
    def test_cycle(self):
        edges = {(0, 1), (1, 2), (2, 3), (0, 3)}
        R, C, P, D, q = challenge.build(4, edges)
        self.assertEqual((len(R), D, q), (97, 16, 42))
        self.assertEqual(
            sum(sum(P[i][u] != P[(i + 1) % 4][u] for u in R) for i in range(4)), 264
        )
        self.assertEqual(challenge.attack(4, edges, False), 97)
        self.assertEqual(challenge.attack(4, edges, True), 97)

    def test_small_optima(self):
        data = rows("subcubic.csv")
        self.assertEqual(len(data), 12908)
        for r in data:
            n = int(r["k"])
            if n > 4:
                continue
            E = {
                e
                for i, e in enumerate(combinations(range(n), 2))
                if int(r["mask"]) >> i & 1
            }
            D, q = transfer.matrix(n, E)
            self.assertEqual(
                min(
                    sum(D[t[i - 1], t[i]] for i in range(n))
                    for t in permutations(range(n))
                ),
                int(r["optimum"]),
            )

    def test_totals(self):
        cases = rows("hardness.csv")
        self.assertEqual(len(cases), 144)
        self.assertTrue(
            all(r["forced"] == r["uniform_alternative"] == "1" for r in cases)
        )
        self.assertEqual(len(rows("graphs.csv")), 33864)
        self.assertEqual(len(rows("sampled.csv")), 4800)
        self.assertEqual(sum(int(r["tours"]) for r in rows("transfer.csv")), 733496)


class TestRevision(unittest.TestCase):
    def test_deduplication(self):
        from audit import canonical

        self.assertEqual(canonical((2, 1, 0, 3)), canonical((0, 1, 2, 3)))
        self.assertEqual(len(rows("distinct.csv")), 2905)
        self.assertEqual(len(rows("instances.csv")), 142)
        for r in rows("hardness.csv"):
            self.assertEqual(
                (r["weighted_status"], r["uniform_status"]), ("INFEASIBLE", "OPTIMAL")
            )

    def test_replication(self):
        from uniqueness import probe

        self.assertEqual(probe(3, {(0, 1)}, 27)[1], "INFEASIBLE")
        cases = rows("uniqueness.csv")
        self.assertEqual(len(cases), 184)
        self.assertEqual(sum(int(r["copies"]) == int(r["k"]) ** 3 for r in cases), 92)
        self.assertTrue(all(r["weighted_status"] == "INFEASIBLE" for r in cases))

    def test_thresholds(self):
        data = rows("threshold.csv")
        self.assertEqual(len(data), 33864)
        for r in data:
            self.assertEqual(r["threshold"] == r["optimum"], r["hamiltonian"] == "1")
            self.assertLessEqual(2 * int(r["christofides"]), 3 * int(r["optimum"]))
