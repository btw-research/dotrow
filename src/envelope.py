"""Complete two-row tradeoff in O(n log n) exact arithmetic operations.

For each required horizontal step z at a given height, the minimum peak
horizontal motion is half the largest path deficit D(z). This alternative
implementation computes its full piecewise-linear graph, with no bisection.
"""

import itertools
from dataclasses import dataclass
from fractions import Fraction as F
from heapq import merge

from two_rows import Layout, check, offsets


@dataclass(frozen=True)
class Piece:
    """D(z) = slope*z + intercept on the closed interval [start,stop]."""

    start: F
    stop: F
    slope: int
    intercept: F

    def value(self, z):
        return self.slope * z + self.intercept


def _ratio(a, b):
    return F(a, b) if type(a) is int else a / b


def _upper(lines):
    """Input by increasing slope, output (slope,intercept,first optimal z)."""
    out = []
    for m, b in lines:
        if out and m == out[-1][0]:
            if b <= out[-1][1]:
                continue
            out.pop()
        while out:
            k, h, t = out[-1]
            begin = _ratio(h - b, m - k)
            if t is None or begin > t:
                break
            out.pop()
        out.append((m, b, begin if out else None))
    return out


def _sum(a, b):
    i = j = 0
    while True:
        m, u, _ = a[i]
        n, v, _ = b[j]
        yield m + n, u + v
        if i + 1 == len(a) and j + 1 == len(b):
            return
        if j + 1 == len(b) or (i + 1 < len(a) and a[i + 1][2] < b[j + 1][2]):
            i += 1
        elif i + 1 == len(a) or b[j + 1][2] < a[i + 1][2]:
            j += 1
        else:
            i += 1
            j += 1


def _neighbors(x, l, r):
    # Paths with only adjacent steps, including the empty path.
    if r - l <= 1:
        return [(0, 0, None)]
    mid = (l + r) // 2
    left = _neighbors(x, l, mid)
    right = _neighbors(x, mid, r)
    a = _upper((-i, x[i]) for i in reversed(range(l, mid)))
    b = _upper((j, -x[j]) for j in range(mid, r))
    cross = _sum(a, b)
    return _upper(
        merge(((m, q) for m, q, _ in left), ((m, q) for m, q, _ in right), cross)
    )


def _skips(x, c):
    # For two or more single steps, a pair can be replaced by one skip
    # if 2z <= c. The remaining single step, if any, may be last.
    a = b = best = 0
    one = None
    for i in range(1, len(x)):
        t = b + x[i - 1] - x[i]
        one = t if one is None else max(one, t)
        a, b = b, (max(0, a + c - (x[i] - x[i - 2])) if i >= 2 else 0)
        best = max(best, b)
    yield 0, best
    if one is not None:
        yield 1, one


def _exact(x):
    if type(x) is int or isinstance(x, F):
        return x
    raise TypeError("use integers or fractions")


def _validate(anchors, diameter):
    c = _exact(diameter)
    x = tuple(map(_exact, anchors))
    if c < 0 or any(a > b for a, b in itertools.pairwise(x)):
        raise ValueError("expected sorted anchors and nonnegative diameter")
    return x, c


def frontier(anchors, diameter):
    """All segments, clipped to [0,diameter], in increasing gap order."""
    x, c = _validate(anchors, diameter)
    if not c:
        return (Piece(F(0), F(0), 0, F(0)),)
    adjacent = _neighbors(x, 0, len(x))
    all_lines = _upper(merge(((m, b) for m, b, _ in adjacent), _skips(x, c)))
    out = []
    for i, (m, b, left) in enumerate(all_lines):
        lo = 0 if left is None else max(0, left)
        hi = c if i + 1 == len(all_lines) else min(c, all_lines[i + 1][2])
        if lo < hi:
            out.append(Piece(F(lo), F(hi), m, F(b)))
    return tuple(out)


def optimum(anchors, diameter):
    """Minimize movement along the entire frontier. Tie break at small gap."""
    x, c = _validate(anchors, diameter)

    def candidates():
        for p in frontier(x, c):
            m, q = p.slope, p.intercept
            for z in p.start, p.stop:
                yield p.value(z) ** 2 - z * z, z, p.value(z)
            if m > 1:
                z = -m * q / (m * m - 1)
                if p.start < z < p.stop:
                    yield p.value(z) ** 2 - z * z, z, p.value(z)

    _, z, d = min(candidates())
    layout = Layout(
        z, (c * c - z * z) / 4, (c * c - z * z + d * d) / 4, offsets(x, c, z)
    )
    if not check(layout, x, c):
        raise ArithmeticError("inconsistent certificate")
    return layout
