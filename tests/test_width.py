"""Check the minimum timeline span against exhaustive exact layouts."""

import itertools
import json
import sys
import unittest
from fractions import Fraction as F
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from envelope import optimum
from two_rows import check
from width import anchors, half_diameter, minimum_width


def verify(x, d):
    result = optimum(x, d)
    assert check(result, x, d)
    y2 = result.height2
    p = [a + b for a, b in zip(x, result.offsets, strict=True)]
    assert max(((a - b)**2 + y2 for a, b in zip(x, p)), default=0) == result.motion2
    for i, j in itertools.combinations(range(len(p)), 2):
        assert (p[i] - p[j])**2 + (4 * y2 if (i - j) % 2 else 0) >= d**2
    return result.motion2


class WidthTest(unittest.TestCase):
    def test_scan(self):
        # Enumerate widths directly, including coincident dates and ties.
        cases = 0
        for size in range(6):
            for dates in itertools.combinations_with_replacement(range(-1, 3), size):
                for d in (0, F(5, 2), 4):
                    cost = [verify(anchors(dates, w), d) for w in range(10)]
                    self.assertEqual(cost, sorted(cost, reverse=True))
                    for budget in (0, F(1, 2), F(d, 2), d):
                        answer = next((w for w, c in enumerate(cost) if c <= budget**2), None)
                        self.assertEqual(minimum_width(iter(dates), d, budget, 9), answer)
                        cases += 1
                    span, pair = half_diameter(dates, d)
                    rounded = None if span is None or span > 9 else ceil(span)
                    self.assertEqual(minimum_width(dates, d, F(d, 2), 9), rounded)
                    if span is None:
                        i, j = pair
                        self.assertLess(i + 1, j)
                        self.assertEqual(dates[i], dates[j])
                    else:
                        at_span = tuple(t * span for t in anchors(dates, 1))
                        self.assertLessEqual(verify(at_span, d), F(d * d, 4))
                        if span:
                            i, j = pair
                            self.assertEqual(at_span[j] - at_span[i], F(d * (j - i - 1), 2))
                            self.assertGreater(verify([v * F(999, 1000) for v in at_span], d),
                                               F(d * d, 4))
        self.assertEqual(cases, 1512)

    def test_releases(self):
        expected = {
            "rust-2015-minor": (364, 364, (0, 92), F(73, 4)),
            "rust-2015-all": (951, F(61808, 65), (31, 36), F(239163779, 14922769)),
        }
        releases = json.loads((ROOT / "examples/releases.json").read_text())
        self.assertEqual(releases.keys(), expected.keys())
        for key, (width, span, pair, previous) in expected.items():
            days = releases[key]["positions"]
            self.assertEqual(half_diameter(days, 8), (span, pair))
            self.assertEqual(minimum_width(days, 8, 4, 4096), width)
            self.assertIsNone(minimum_width(days, 8, 4, width - 1))
            self.assertEqual(verify(anchors(days, width), 8), 16)
            self.assertEqual(verify(anchors(days, width - 1), 8), previous)
            self.assertGreater(previous, 16)

    def test_free_centers(self):
        # Match the triangle-inequality lower bound without symmetric rows.
        for a, b, h, denominator, two_rows in [
            (3, 120, 64, 85, F(13, 4)),
            (4, 360, 81, 410, F(1)),
        ]:
            r = F(25 - a**2, 10)
            x = a + F(b, denominator)
            y = -F(h, denominator)
            self.assertEqual((x - a)**2 + y**2, r**2)
            self.assertEqual(x**2 + (r - y)**2, 25)
            self.assertGreaterEqual(2 * x, 5)
            self.assertEqual(verify((-a, 0, a), 5), two_rows)
            self.assertLess(r**2, two_rows)

    def test_inputs(self):
        self.assertEqual(anchors([F(-1, 2), 0, 1], 10), (0, F(10, 3), 10))
        self.assertEqual(anchors([2, 2], 8), (0, 0))
        self.assertEqual(minimum_width([0, 0], 2, 1, 0), 0)
        self.assertIsNone(minimum_width([0, 0], 2, 0, 10**10))
        for dates in ([0, 0.5], [True], ["Monday"]):
            with self.assertRaises(TypeError):
                minimum_width(dates, 2, 1, 10)
            with self.assertRaises(TypeError):
                half_diameter(dates, 2)
        for args in [([0], 1.0, 0, 3), ([], 3, True, 4)]:
            with self.assertRaises(TypeError):
                minimum_width(*args)
        for args in [([1, 0], 2, 1, 2), ([], -1, 1, 2), ([], 1, -1, 2),
                     ([], 0, 0, -1), ([], 0, 0, 1.0), ([], 0, 0, False)]:
            with self.assertRaises(ValueError):
                minimum_width(*args)
        with self.assertRaises(ValueError):
            half_diameter([1, 0], 1)
        with self.assertRaises(ValueError):
            half_diameter([], -1)


if __name__ == "__main__":
    unittest.main()
