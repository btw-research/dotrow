# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Reproduce first feasible widths at half a diameter of movement."""

import csv
import json
import sys
from fractions import Fraction as F
from itertools import combinations
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from envelope import optimum
from two_rows import check
from width import anchors, half_diameter, minimum_width


def fits_at_height(x, diameter, gap, height2):
    # The three choices below each leave a horizontal allowance of gap/2.
    assert 4 * height2 + gap**2 == diameter**2
    p = []
    for i, a in enumerate(x):
        center = a - F(gap, 2)
        if i:
            center = max(center, p[-1] + gap)
        if i > 1:
            center = max(center, p[-2] + diameter)
        if center > a + F(gap, 2):
            return False
        p.append(center)
    assert all((v - a)**2 + height2 <= F(diameter**2, 4) for v, a in zip(p, x))
    for i, j in combinations(range(len(p)), 2):
        vertical2 = 4 * height2 if (i - j) % 2 else 0
        assert (p[i] - p[j])**2 + vertical2 >= diameter**2
    return True


def rows(series, data, diameter):
    days, labels = data["positions"], data["labels"]
    span, block = half_diameter(days, diameter)
    i, j = block
    # With x fixed, the tightest consecutive triple dictates the span.
    k = min(range(len(days) - 2), key=lambda t: days[t + 2] - days[t])
    fixed = F(diameter * (days[-1] - days[0]), days[k + 2] - days[k])
    for method, threshold, gap, left, right in [
        ("two-rows", span, F(diameter, 2), i, j),
        ("fixed-x", fixed, 0, k, k + 2),
        ("baseline", 2 * span, diameter, i, j),
    ]:
        width = ceil(threshold)
        height2 = F(diameter**2 - gap**2, 4)
        if method == "two-rows":
            assert width == minimum_width(days, diameter, F(diameter, 2), 8192)
        for w in (width - 1, width):
            x = anchors(days, w)
            fits = fits_at_height(x, diameter, gap, height2)
            assert fits == (w >= threshold)
            result = optimum(x, diameter)
            assert check(result, x, diameter)
            if method == "two-rows":
                assert fits == (4 * result.motion2 <= diameter**2)
            yield [series, len(days), diameter, method, labels[left], labels[right],
                   days[right] - days[left], threshold, w, int(fits), result.motion2]


def main():
    series = json.loads((ROOT / "examples/releases.json").read_text())
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["series", "count", "diameter", "method", "first", "last",
                  "days", "minimum_span", "width", "fits", "two_row_motion2"])
    for name, data in series.items():
        for diameter in (8, 13):
            out.writerows(rows(name, data, diameter))


if __name__ == "__main__":
    main()
