"""Exact finite illustrations for Predicting prefixes with finite lists.

Coordinates and time indices start at one. Only the finite operations in the
paper are implemented. The infinite set and a dominating function are not
computable here. Use small inputs. Full search is exponential in the length.
"""

from fractions import Fraction
from itertools import product
from math import comb
import json


def _check_int(n, lower):
    if type(n) is not int or n < lower:
        raise ValueError(f"expected an integer at least {lower}")


def _cost(length, j):
    k = (2 * j - length) ** 2 // (4 * length)
    return (1 << k) + Fraction(1 << length, 2 * (length + 1) * comb(length, j))


def minimize(length, entries):
    """Return the first minimum word, its score and its masses by distance.

    Entries are pairs (binary string, nonnegative int or Fraction).
    An empty list still has a prescribed positive word length.
    """
    _check_int(length, 1)
    weights = {}
    for word, weight in entries:
        if not isinstance(word, str) or len(word) != length or set(word) - set("01"):
            raise ValueError("a binary word has the wrong length or alphabet")
        if type(weight) not in (int, Fraction) or weight < 0:
            raise ValueError("weights must be nonnegative exact rationals")
        v = int(word, 2)
        weights[v] = weights.get(v, Fraction(0)) + weight
    if not any(weights.values()):
        return "0" * length, Fraction(0), (Fraction(0),) * (length + 1)
    costs = [_cost(length, j) for j in range(length + 1)]

    def score(z):
        return sum(weight * costs[(z ^ v).bit_count()] for v, weight in weights.items())

    best = min(range(1 << length), key=score)
    shells = [Fraction(0)] * (length + 1)
    for v, weight in weights.items():
        shells[(best ^ v).bit_count()] += weight
    return format(best, f"0{length}b"), score(best), tuple(shells)


def verify_bounds(shells):
    """Check (1) and (1a) for all thresholds with exact comparisons.

    It suffices to test all possible positive deviations. Raising
    to the power 4L eliminates fractional exponents in (1).
    """
    length = len(shells) - 1
    _check_int(length, 1)
    if any(type(w) not in (int, Fraction) or w < 0 for w in shells):
        raise ValueError("invalid shell mass")
    total = sum(shells)
    tails = {}
    for j, mass in enumerate(shells):
        if (1 << length) * mass > 4 * (length + 1) * total * comb(length, j):
            return False
        d = abs(2 * j - length)
        if d:
            tails[d] = tails.get(d, 0) + mass
    running = 0
    limit = (4 * total) ** (4 * length)
    for d in sorted(tails, reverse=True):
        running += tails[d]
        if running ** (4 * length) * (1 << (d * d)) > limit:
            return False
    return True


def layer(m, e):
    """Half-open Python range of one-based coordinates, excluding the marker."""
    _check_int(m, 1)
    _check_int(e, 0)
    half = 1 << (m - 1)
    start = half + half // 3 ** (e + 1) + 1
    stop = min(2 * half, half + half // 3 ** e + 1)
    return range(start, stop)


def free_positions(length, h):
    """Sorted positions unavailable from the first h fixed layers alone."""
    _check_int(length, 1)
    _check_int(h, 1)
    result = []
    for m in range(1, (length - 1).bit_length() + 1):
        half = 1 << (m - 1)
        result.extend(range(half + 1, min(length, half + half // 3 ** h) + 1))
        if 2 * half <= length:
            result.append(2 * half)
    return tuple(result)


def assign(window, h, known_bit):
    """Assign the lexicographic completions of a prefix of length 2M.

    window holds (time, requested length, capacity) triples from one dyadic
    window. known_bit(i) supplies '0' or '1' for covered coordinates. It is
    never queried on free coordinates or the first bit. Duplicate slots and
    repeated truncations are retained. The result is a time-to-list mapping.
    """
    _check_int(h, 1)
    rows = list(window)
    if not rows:
        return {}
    output = {}
    base = None
    for time, length, budget in rows:
        for value, lower in ((time, 1), (length, 1), (budget, 0)):
            _check_int(value, lower)
        if time in output:
            raise ValueError("duplicate time")
        if base is None:
            base = 1 << (length.bit_length() - 1)
        if not base <= length < 2 * base:
            raise ValueError("requested lengths lie in different windows")
        output[time] = []
    free = free_positions(2 * base, h)
    skip = set(free)
    tpl = ["0"] * (2 * base)
    for i in range(2, 2 * base + 1):
        if i not in skip:
            bit = known_bit(i)
            if bit not in ("0", "1"):
                raise ValueError("known_bit must return a binary digit")
            tpl[i - 1] = bit
    fillings = product("01", repeat=len(free))
    for time, length, budget in sorted(rows):
        for _ in range(budget):
            fill = next(fillings, None)
            if fill is None:
                return output
            for i, bit in zip(free, fill):
                tpl[i - 1] = bit
            output[time].append("".join(tpl[:length]))
    return output


def example():
    entries = [
        ("0000000000", Fraction(3, 5)),
        ("0000000000", Fraction(1, 15)),
        ("1000011110", Fraction(1, 3)),
        ("0100110011", Fraction(1, 6)),
        ("0101010101", Fraction(1, 2)),
        ("1111001000", Fraction(2, 7)),
    ]
    word, score, shells = minimize(10, entries)
    times = [(9, 6, 3), (3, 7, 5), (5, 4, 1)]
    guesses = assign(times, 2, lambda i: str(i % 2))
    return {
        "choice": word,
        "score": str(score),
        "shell_masses": list(map(str, shells)),
        "bounds_hold": verify_bounds(shells),
        "positions_3_0": list(layer(3, 0)),
        "positions_3_1": list(layer(3, 1)),
        "free_8_2": list(free_positions(8, 2)),
        "slots": {str(t): guesses[t] for t in sorted(guesses)},
    }


if __name__ == "__main__":
    print(json.dumps(example(), indent=2, sort_keys=True))
