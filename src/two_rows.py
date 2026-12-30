"""Exact optimum for equal marks on two symmetric horizontal rows.

Give the anchors as nondecreasing integers and include padding in diameter.
All output values are exact. Use sqrt(height2) with alternating signs for y.
"""

import itertools
from dataclasses import dataclass
from fractions import Fraction as F


@dataclass(frozen=True)
class Layout:
    gap: F
    height2: F
    motion2: F
    offsets: tuple[F, ...]


def sweep(x, c, z):
    """Return the active line slopes and value of the largest deficit.

    A path takes steps of length one or two, accumulating z or c respectively.
    A path of length zero is always allowed.
    """

    def advance(state, k, delta):
        cost, left, right = state
        return cost + delta, left + k, right + k

    empty = (0, 0, 0)
    prev, last, peak = empty, empty, empty
    for i in range(1, len(x)):
        choices = [empty, advance(last, 1, z - (x[i] - x[i - 1]))]
        if i > 1:
            choices.append(advance(prev, 0, c - (x[i] - x[i - 2])))
        high = max(r[0] for r in choices)
        prev, last = (
            last,
            (
                high,
                min(r[1] for r in choices if r[0] == high),
                max(r[2] for r in choices if r[0] == high),
            ),
        )
        if peak[0] < high:
            peak = last
        elif peak[0] == high:
            peak = high, min(peak[1], last[1]), max(peak[2], last[2])
    return peak


def offsets(x, c, z):
    """Midpoint of the two extreme schedules with optimal horizontal drift."""

    def deficits(a):
        p = [0] * len(a)
        for i in range(1, len(a)):
            p[i] = max(0, p[i - 1] + z - (a[i] - a[i - 1]))
            if i > 1:
                p[i] = max(p[i], p[i - 2] + c - (a[i] - a[i - 2]))
        return p

    a = deficits(x)
    b = deficits([-v for v in reversed(x)])
    return tuple(F(u - v) / 2 for u, v in zip(a, reversed(b)))


def optimum(anchors, diameter):
    """Solve exactly in logarithmically many linear sweeps on the integer grid."""
    x = tuple(anchors)
    if not all(type(u) is int for u in x) or any(
        a > b for a, b in itertools.pairwise(x)
    ):
        raise ValueError("ordered integer anchors required")
    c = diameter
    if type(c) is not int or c < 0:
        raise ValueError("nonnegative integer diameter required")
    n = len(x)
    # Breakpoints have denominator <= n. Smooth interior optima have
    # denominator <= n². A dyadic bracket narrower than 1/n⁴ isolates one.
    bound = max(1, n * n)
    a, b = F(0), F(c)
    if c and n > 1:
        while (b - a) * bound * bound >= 1:
            z = (a + b) / 2
            peak, _, slope = sweep(x, c, z)
            if peak * slope >= z:
                b = z
            else:
                a = z
        z = ((a + b) / 2).limit_denominator(bound)
    else:
        z = b
    peak, left, right = sweep(x, c, z)
    if not (
        a <= z <= b and (z == 0 or left * peak <= z) and (z == c or z <= right * peak)
    ):
        raise ArithmeticError("failed optimum check")
    # At zero an isolated zero of the derivative may be a local maximum.
    if z == 0 and c and right == 0:
        raise ArithmeticError("spurious endpoint")
    return Layout(
        z, F(c * c - z * z) / 4, F(c * c - z * z + peak * peak) / 4, offsets(x, c, z)
    )


def check(layout, x, c):
    """Direct witness check. Use also for large instances. Linear in len(x)."""
    if len(layout.offsets) != len(x) or any(a > b for a, b in itertools.pairwise(x)):
        return False
    z = layout.gap
    h2 = layout.height2
    if not (0 <= z <= c and h2 >= 0 and 4 * h2 + z * z == c * c):
        return False
    if any(d * d + h2 > layout.motion2 for d in layout.offsets):
        return False
    p = [v + d for v, d in zip(x, layout.offsets)]
    if not all(b - a >= z for a, b in itertools.pairwise(p)) or not all(
        b - a >= c for a, b in zip(p, p[2:])
    ):
        return False
    peak, left, right = sweep(x, c, z)
    return (
        4 * layout.motion2 == c * c - z * z + peak * peak
        and (z > 0 or c == 0 or right > 0)
        and (z == 0 or left * peak <= z)
        and (z == c or z <= right * peak)
    )
