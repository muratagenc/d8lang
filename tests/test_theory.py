"""Proof tests: every closed form in docs/THEORY.md is checked against brute-force simulation over a grid."""
import itertools, random, unittest
from d8lang import theory as T

GRID = list(itertools.product([1, 2, 3, 5, 11], [1, 2, 3, 4, 8], [0, 500, 2500], [100, 752]))


class Theorem1(unittest.TestCase):
    def test_closed_form_equals_simulation(self):
        for N, R, P, m in GRID:
            for seq in (False, True):
                self.assertAlmostEqual(T.total_full(N, R, P, m, seq), T.simulate(N, R, P, m, seq), places=6)

    def test_history_share_increases_to_one(self):
        N, P, m = 10, 2500, 752
        shares = [(T.total_full(N, R, P, m) - N * R * (P + m)) / T.total_full(N, R, P, m) for R in range(1, 200)]
        self.assertTrue(all(b >= a for a, b in zip(shares, shares[1:])))
        self.assertGreater(shares[-1], 0.99)


class Theorem2(unittest.TestCase):
    def test_iff_matches_simulation(self):
        rnd = random.Random(7)
        for _ in range(3000):
            N, R = rnd.randint(1, 12), rnd.randint(1, 8)
            m, rho, C = rnd.randint(50, 1500), rnd.uniform(0.3, 1.0), rnd.randint(0, 3000)
            saves = T.simulate(N, R, 2500, m, rho=rho, C=C) < T.simulate(N, R, 2500, m)
            if abs((1 - rho) * m * (N * (R - 1) / 2 + 1) - C) > 1e-6:
                self.assertEqual(T.d8_saves(N, R, m, rho, C), saves)

    def test_pilot_numbers(self):
        self.assertTrue(T.d8_saves(10, 2, 752, 0.79, 248))
        self.assertTrue(T.d8_saves(10, 2, 665, 0.914, 248))
        self.assertFalse(T.d8_saves(1, 1, 665, 0.914, 248))


class Theorem3(unittest.TestCase):
    def test_floor(self):
        rnd = random.Random(3)
        for _ in range(1000):
            a, b = rnd.random(), rnd.random()
            prose = rnd.uniform(b, 1.0)  # any achievable prose ratio >= beta
            self.assertGreaterEqual(a + (1 - a) * prose, T.rho_floor(a, b) - 1e-12)
            self.assertGreaterEqual(T.rho_floor(a, b), a)


class Theorem4(unittest.TestCase):
    def test_ledger_reads_within_bound(self):
        rnd = random.Random(5)
        for _ in range(500):
            N, R, k, l = rnd.randint(1, 11), rnd.randint(1, 8), rnd.randint(1, 20), rnd.randint(10, 80)
            adds = [rnd.randint(0, k) for _ in range(R)]
            size = lambda r: sum(adds[: r - 1]) * l  # ledger read in round r holds claims of rounds < r
            hist = T.simulate(N, R, 0, 0, ledger=size)
            self.assertLessEqual(hist, T.ledger_history_bound(N, R, k, l) + 1e-9)

    def test_archived_ledger_is_linear(self):
        N, Lmax = 10, 3000
        reads = [T.simulate(N, R, 0, 0, ledger=lambda r: Lmax) for R in (10, 20, 40)]
        self.assertAlmostEqual(reads[1] / reads[0], 2.0); self.assertAlmostEqual(reads[2] / reads[1], 2.0)


class Theorem5(unittest.TestCase):
    def test_iff_by_counting(self):
        rnd = random.Random(11)
        for _ in range(3000):
            u, q, c = rnd.randint(0, 30), rnd.randint(0, 20), rnd.randint(1, 40)
            t, a, e = rnd.randint(2, 30), rnd.randint(1, 3), rnd.randint(3, 40)
            without = u * t * (q + 1)
            with_alias = u * a * (q + 1) + c * e
            if without != with_alias:
                self.assertEqual(T.alias_saves(u, q, t, a, c, e), with_alias < without)


if __name__ == "__main__":
    unittest.main()
