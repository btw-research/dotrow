# /// script
# dependencies = []
# requires-python = ">=3.10"
# ///
"""Compare exact solvers and JavaScript against exhaustive small examples."""

import itertools as it
import json
import random
import subprocess
import sys
from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import envelope
import two_rows


def losses(x, c):
    # Every pair of endpoints and every sequence of skips and steps.
    lines = {(0, 0)}
    for i, j in it.combinations(range(len(x)), 2):
        for k in range((j - i) // 2 + 1):
            lines.add((j - i - 2 * k, k * c - x[j] + x[i]))
    return lines


def minimum(ls, c):
    # Try every crossing and stationary point, even on inactive lines.
    pts = {F(0), F(c)}
    for m, b in ls:
        if m >= 2:
            pts.add(F(-m * b, m * m - 1))
    for (m, b), (n, d) in it.combinations(ls, 2):
        if n != m:
            pts.add(F(d - b, m - n))

    def value(z):
        return (max(m * z + b for m, b in ls) ** 2 + c * c - z * z) / 4

    return min(value(z) for z in pts if 0 <= z <= c)


def exact_brute(x, c):
    return minimum(losses(x, c), c)


def full_brute(x, c):
    # No sorting or alternation assumption. Each order and row assignment
    # gives a different set of pair constraints and its own best height.
    def possibilities():
        for a in set(it.permutations(x)):
            for tail in it.product((0, 1), repeat=len(x) - 1):
                rows = (0,) + tail
                lines = {(0, 0)}
                for size in range(2, len(x) + 1):
                    for path in it.combinations(range(len(x)), size):
                        m = sum(rows[i] != rows[j] for i, j in it.pairwise(path))
                        b = (size - 1 - m) * c + a[path[0]] - a[path[-1]]
                        lines.add((m, b))
                yield minimum(lines, c)

    return min(possibilities())


def all_colors(x, c, z):
    # Enumerate which anchor occupies which place left to right, and all
    # 2^(n-1) two-lane assignments up to reflection of the entire drawing.
    best = None
    for a in set(it.permutations(x)):
        for tail in it.product((0, 1), repeat=len(x) - 1):
            word = (0,) + tail
            y = list(a)
            for i in range(1, len(x)):
                for j in range(i):
                    y[i] = max(y[i], y[j] + (c if word[j] == word[i] else z))
            q = max(y[i] - a[i] for i in range(len(x)))
            if best is None or q < best:
                best = q
    return best


def controls(cases):
    count = order = full = 0
    for n in range(6):
        for x in it.combinations_with_replacement(range(6), n):
            for c in (0, 1, 3, 5):
                s = two_rows.optimum(x, c)
                assert two_rows.check(s, x, c)
                assert envelope.optimum(x, c).motion2 == s.motion2
                assert s.motion2 == exact_brute(x, c), (x, c, s)
                cases.append((x, c, sqrt(s.motion2)))
                if 1 <= n <= 3:
                    assert s.motion2 == full_brute(x, c), (x, c, s)
                    full += 1
                count += 1
                if 1 <= n <= 4 and c in (1, 3):
                    for z in {s.gap, F(0), F(c), F(c, 3)}:
                        assert two_rows.sweep(x, c, z)[0] == all_colors(x, c, z)
                        order += 1
    rng = random.Random(34156)
    largest = 10**42
    for _ in range(160):
        n = rng.randrange(1, 10)
        scale = rng.choice([1, 107, 10**6, largest])
        c = rng.randrange(19) * scale
        x = sorted(
            (rng.randrange(-12, 12) * scale + rng.randrange(6)) for _ in range(n)
        )
        s = two_rows.optimum(x, c)
        assert two_rows.check(s, x, c)
        assert envelope.optimum(x, c).motion2 == s.motion2
        for p in envelope.frontier(x, c):
            for z in (p.start, (p.start + p.stop) / 2, p.stop):
                assert p.value(z) == two_rows.sweep(x, c, z)[0]
        assert s.motion2 == exact_brute(x, c)
        count += 1
    return count, order, full


def known_layouts():
    # The two-point deficit is 1/4 even when binary64 subtraction loses it.
    big = 2**52
    assert envelope.optimum([F(-3, 4), big], big + 1).motion2 == F(1, 64)

    # At z = 9/2, the pair deficit z-2 and full span 3z-11 tie at 5/2.
    # The active slopes 1 and 3 straddle the minimum since 5/2 < z < 15/2.
    x = [0, 2, 9, 11]
    p = two_rows.optimum(x, 6)
    assert p.gap == F(9, 2) and p.height2 == F(63, 16)
    assert p.offsets == (F(-5, 4), F(5, 4)) * 2
    assert p.motion2 == envelope.optimum(x, 6).motion2 == F(11, 2)

    # Five coincident anchors give D(z) = max(4, 4z). The cost decreases
    # to z = 1 and then increases. A cross beats the two rows.
    x = [0] * 5
    p = two_rows.optimum(x, 2)
    assert p.gap == 1 and p.motion2 == envelope.optimum(x, 2).motion2 == F(19, 4)
    cross = [(0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)]
    assert max(a * a + b * b for a, b in cross) == 4 < p.motion2
    for (a, b), (u, v) in it.combinations(cross, 2):
        assert (a - u)**2 + (b - v)**2 >= 4


def failure_controls():
    for f in [
        lambda: two_rows.optimum([1, 0], 2),
        lambda: two_rows.optimum([0, 2], -1),
        lambda: two_rows.optimum([0.0], 1),
        lambda: envelope.optimum([0, 3.1], 2),
        lambda: envelope.frontier([1, 0], F(3, 2)),
    ]:
        try:
            f()
        except (ValueError, TypeError):
            continue
        raise AssertionError(f)
    x = [0, 3, 6]
    s = two_rows.optimum(x, 5)
    assert s.motion2 == F(13, 4) and s.offsets == (-1, 0, 1)
    assert not two_rows.check(replace(s, motion2=3), x, 5)
    assert not two_rows.check(replace(s, offsets=(0, 0, 0)), x, 5)
    assert envelope.optimum([F(v, 2) for v in x], F(5, 2)).motion2 == F(13, 16)

    # A drawing outside the two rows beats their exact minimum of 1.
    assert two_rows.optimum([0, 4, 8], 5).motion2 == 1
    dx = [-360, 0, 360]
    dy = [-81, 369, -81]
    assert max(u * u + v * v for u, v in zip(dx, dy)) == 369**2
    assert F(369, 410) == F(9, 10)
    for i, j in it.combinations(range(3), 2):
        gap = 4 * 410 * (j - i) + dx[j] - dx[i]
        assert gap**2 + (dy[j] - dy[i])**2 >= (5 * 410)**2


def four_pixels(row):
    # Coordinates are in units of 1/3863 px. At height sqrt(12) the
    # required horizontal step is exactly 4 px, half the diameter.
    scale = row["domain"][1]
    placed = []
    for day in row["positions"]:
        x = day * 960
        p = max(x - 2 * scale, placed[-1] + 4 * scale) if placed else x - 2 * scale
        assert abs(p - x) <= 2 * scale
        placed.append(p)
    for tag, shift in (("1.22.0", -2), ("1.22.1", 2)):
        i = row["labels"].index(tag)
        assert placed[i] - row["positions"][i] * 960 == shift * scale
    for i, j in it.combinations(range(len(placed)), 2):
        vertical2 = 48 if (j - i) % 2 else 0
        assert (placed[j] - placed[i])**2 + vertical2 * scale**2 >= 64 * scale**2


def timelines(cases):
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "examples/releases.json").read_text())
    all_dates = data["rust-2015-all"]
    assert all_dates["dates"][0] == "2015-05-15"
    assert all_dates["dates"][-1] == "2025-12-11"
    for tag in ("1.22.0", "1.22.1"):
        assert all_dates["dates"][all_dates["labels"].index(tag)] == "2017-11-22"
    four_pixels(all_dates)
    # On the crowded preset, equally spaced centers from -256 through 576
    # attain the required 832 px span. Check the assignment independently.
    shifts = [
        F(-256) + F(13 * i, 2) - F(320 * day, 3863)
        for i, day in enumerate(all_dates["positions"])
    ]
    assert max(map(abs, shifts)) == 256
    assert 256**2 + F(507, 16) == F(1049083, 16)
    for name, n in (("all", 129), ("minor", 93)):
        row = data["rust-2015-" + name]
        dates = list(map(date.fromisoformat, row["dates"]))
        assert len(dates) == len(set(row["labels"])) == n == len(row["labels"])
        assert row["positions"] == [(d - dates[0]).days for d in dates]
        assert row["domain"] == [0, 3863] == [0, row["positions"][-1]]
        if name == "minor":
            assert row["labels"] == [f"1.{i}.0" for i in range(n)]
            assert row["dates"] == [
                d for t, d in zip(all_dates["labels"], all_dates["dates"])
                if t.endswith(".0")
            ]
        for width, diameter in it.product((320, 640, 960, 1440), (8, 13)):
            # Clear the common denominator before the integer computation.
            scale = row["domain"][1]
            x = [p * width for p in row["positions"]]
            c = diameter * scale
            s = two_rows.optimum(x, c)
            assert two_rows.check(s, x, c)
            assert envelope.optimum(x, c).motion2 == s.motion2
            y = [u + dx for u, dx in zip(x, s.offsets)]
            for i, j in it.combinations(range(n), 2):
                rise2 = 4 * s.height2 if (i - j) % 2 else 0
                assert (y[j] - y[i])**2 + rise2 >= c * c
            r2 = s.motion2 / scale**2
            if (n, width, diameter) == (129, 960, 8):
                assert r2 == 16
            if (n, width, diameter) == (129, 320, 13):
                assert r2 == F(1049083, 16)
            cases.append(([v / scale for v in x], diameter, sqrt(r2)))
            print(
                f"{n:3d} dates  {width:4d} px  diameter {diameter:2d}  "
                f"max {sqrt(r2):.6f} px"
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run without optimization")
    known_layouts()
    failure_controls()
    cases = []
    total, fixed, full = controls(cases)
    assert (total, full, len(cases)) == (2008, 332, 1848)
    print(f"{total} exact comparisons, {full} with all orders, rows and heights")
    print(f"{fixed} fixed-gap comparisons over orders and rows")
    timelines(cases)
    assert len(cases) == 1864
    sys.stdout.flush()
    subprocess.run(
        ["node", str(Path(__file__).with_name("compare.mjs"))],
        input=json.dumps(cases),
        text=True,
        check=True,
    )
