"""Cross-check the small examples with independent direct calculations."""

from fractions import Fraction
from itertools import product
from math import comb
import unittest

from sampling_lists import _cost, assign, free_positions, layer, minimize, verify_bounds


def words(length):
    return ["".join(s) for s in product("01", repeat=length)]


def distance(x, y):
    return sum(a != b for a, b in zip(x, y))


def reference(length, entries):
    def score(z):
        d = [(distance(z, v), w) for v, w in entries]
        base = sum(w * 2 ** int((j - Fraction(length, 2)) ** 2 / length)
                   for j, w in d)
        shell = sum(Fraction(w, comb(length, j)) for j, w in d)
        return base + shell * Fraction(2 ** length, 2 * length + 2)

    return min((score(z), z) for z in words(length))


class TestWeighted(unittest.TestCase):
    def test_exact_choice(self):
        for size in range(1, 5):
            for x, y in product(words(size), repeat=2):
                inputs = [(x, Fraction(2, 5)), (y, 1), (y, Fraction(1, 4))]
                z, score, shells = minimize(size, iter(inputs))
                self.assertEqual((score, z), reference(size, inputs))
                self.assertEqual(sum(shells), Fraction(33, 20))
                self.assertLessEqual(score, 2 * sum(shells))
                self.assertTrue(verify_bounds(shells))

    def test_uniform(self):
        for size in range(1, 8):
            z, _, shells = minimize(size, ((v, 1) for v in words(size)))
            self.assertEqual(z, "0" * size)
            self.assertEqual(shells, tuple(comb(size, j) for j in range(size + 1)))
            self.assertTrue(verify_bounds(shells))

    def test_degenerate(self):
        self.assertEqual(minimize(3, []), ("000", 0, (0, 0, 0, 0)))
        self.assertEqual(minimize(1, [("1", 0)]), ("0", 0, (0, 0)))
        self.assertTrue(verify_bounds([0, 0]))
        self.assertFalse(verify_bounds([1] + [0] * 16))

    def test_tail_failure_without_shell_failure(self):
        size = 100
        shells = [comb(size, j) if abs(2 * j - size) >= 30 else 0
                  for j in range(size + 1)]
        total = sum(shells)
        for j, mass in enumerate(shells):
            self.assertLessEqual(mass * 2 ** size, 4 * (size + 1) * total * comb(size, j))
        self.assertFalse(verify_bounds(shells))

    def test_large_cost_exponent(self):
        self.assertEqual(_cost(16, 0), 16 + Fraction(2 ** 16, 34))
        self.assertEqual(_cost(16, 16), _cost(16, 0))
        self.assertEqual(_cost(16, 8), 1 + Fraction(2 ** 16, 34 * comb(16, 8)))

    def test_bad_input(self):
        for args in [(0, []), (1, [("0", -1)]), (1, [("1", 0.1)]),
                     (1, [("2", 0)]), (1, [("00", 1)])]:
            with self.assertRaises(ValueError):
                minimize(*args)


class TestIntervals(unittest.TestCase):
    def test_partition(self):
        for m in range(1, 12):
            covered = [i for e in range(m + 1) for i in layer(m, e)]
            self.assertEqual(sorted(covered), list(range(2 ** (m - 1) + 1, 2 ** m)))

    def test_bound_and_complement(self):
        for h in range(1, 7):
            known = {1}
            for m in range(1, 10):
                for e in range(h):
                    known.update(layer(m, e))
            for n in range(1, 513):
                other = tuple(i for i in range(1, n + 1) if i not in known)
                self.assertEqual(free_positions(n, h), other)
                self.assertLess(len(other), n.bit_length() - 1 + Fraction(2 * n, 3 ** h))

    def test_nonmonotone(self):
        window = [(11, 6, 8), (2, 7, 3), (4, 4, 0), (6, 4, 2)]
        known = {3: "1", 5: "0", 6: "1", 7: "1"}
        result = assign(window, 2, known.__getitem__)
        self.assertEqual(list(map(len, [result[t] for t in (2, 4, 6, 11)])), [3, 0, 2, 3])
        self.assertEqual(result[2], ["0010011", "0010011", "0011011"])
        for x in words(8):
            if x[0] == "0" and all(x[i - 1] == bit for i, bit in known.items()):
                self.assertTrue(any(x[:r] in result[t] for t, r, _ in window))

    def test_edges(self):
        self.assertEqual(assign([], 1, None), {})
        self.assertEqual(assign([(1, 1, 3)], 1, None), {1: ["0", "0"]})
        for window in [[(3, 1, 1), (4, 2, 1)], [(1, 1, 1), (1, 1, 0)], [(1, 3, -1)]]:
            with self.assertRaises(ValueError):
                assign(window, 1, lambda i: "1")


if __name__ == "__main__":
    unittest.main()
