# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Check both sides of a free-height movement bound on 93 dated markers."""

import csv
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from envelope import optimum
from two_rows import check
from width import anchors


def verify_drawing(x, points, diameter, budget):
    """Check the actual squared movement and every distance, including long edges."""
    if len(x) != len(points):
        return False
    if any(u*u + p*p > budget**2 for u, p in points):
        return False
    for i, j in combinations(range(len(x)), 2):
        u, p = points[i]
        v, q = points[j]
        if (x[j] - x[i] + v - u)**2 + (q - p)**2 < diameter**2:
            return False
    return True


def contradiction(x, points, diameter, budget):
    """Return the first impossible index, or None when inconclusive.

    This uses the offsets only to select a valid affine inequality for each
    adjacent pair. The hypothetical drawing may use arbitrary offsets.
    """
    low = -budget
    for i in range(len(x) - 1):
        d = x[i + 1] - x[i]
        a, h = points[i]
        b, k = points[i + 1]
        if h == 0 or k == 0:
            return None
        t = abs(F(k, h))
        A = t * a + b
        left, right = 2 * t * (d + A), 2 * (t * d - A)
        if left < 0 or right <= 0:
            return None
        need = t * (diameter**2 - d**2) - (t + 1)**2 * budget**2 - A**2
        low = max(-budget, (need + left * low) / right)
        if low > budget:
            return i + 1
    return None


def main():
    if not __debug__:
        raise RuntimeError("enable assertions for the certificate checks")
    days = json.loads((ROOT / "examples/releases.json").read_text())["rust-2015-minor"]["positions"]
    x = anchors(days, 640)
    with (ROOT / "evidence/free640.csv").open() as f:
        data = csv.DictReader(f)
        offsets = [(F(int(row["dx_nano"]), 10**9), F(int(row["dy_nano"]), 10**9))
                   for row in data]
    assert len(x) == len(offsets) == 93
    lo, hi = F("1.970450"), F("1.970453")
    assert verify_drawing(x, offsets, 8, hi)
    assert not verify_drawing(x, offsets, 8, lo)
    assert not verify_drawing(x, [(0, 0)] * len(x), 8, hi)
    assert contradiction(x, offsets, 8, lo) == 92
    assert contradiction(x, offsets, 8, hi) is None
    result = optimum(x, 8)
    assert check(result, x, 8)
    assert result.motion2 == F(58540304, 14922769)
    assert F("1.980627")**2 < result.motion2 < F("1.980628")**2
    print("93 movements, 4278 pairs. Free optimum in (1.970450, 1.970453] px")
    print("Two symmetric rows:", result.motion2, "px^2,", round(sqrt(result.motion2), 7), "px")


if __name__ == "__main__":
    main()
