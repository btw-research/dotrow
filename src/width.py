"""Find the first whole-pixel timeline width that fits a movement budget."""

from fractions import Fraction as F

from envelope import optimum


def _positions(values):
    values = tuple(values)
    if any(type(v) is not int and not isinstance(v, F) for v in values):
        raise TypeError("use integer or Fraction dates")
    if any(a > b for a, b in zip(values, values[1:])):
        raise ValueError("dates must be sorted")
    if not values or values[0] == values[-1]:
        return (F(0),) * len(values)
    span = values[-1] - values[0]
    return tuple(F(x - values[0]) / span for x in values)


def _width(w):
    if type(w) is not int or w < 0:
        raise ValueError("width must be a nonnegative whole number")


def anchors(dates, width):
    """Scale sorted dates from first to last. Identical dates stay at zero."""
    _width(width)
    return tuple(width * t for t in _positions(dates))


def minimum_width(dates, diameter, budget, max_width):
    """Return the least feasible integer span in [0,max_width], else None.

    All dates, the diameter and budget must be integers or Fractions.
    Scale dates linearly onto [0,width]. The drawing itself can extend
    beyond either end. Dot centers lie on two symmetric rows.
    """
    _width(max_width)
    if type(budget) is not int and not isinstance(budget, F):
        raise TypeError("use an integer or Fraction budget")
    if budget < 0:
        raise ValueError("budget must be nonnegative")
    points = _positions(dates)

    def fits(width):
        layout = optimum((width * t for t in points), diameter)
        return layout.motion2 <= budget * budget

    if not fits(max_width):
        return None
    # Increasing the width keeps each old offset feasible. In sorted
    # order every horizontal separation stays the same or increases.
    lo, hi = -1, max_width
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if fits(mid):
            hi = mid
        else:
            lo = mid
    return hi


def half_diameter(dates, diameter):
    """Return (least rational span, limiting pair) at budget diameter/2.

    Check all contiguous blocks independently of the optimizer. A pair
    (i,j) indexes the first and last dates of a block forcing this span.
    None for the span means no width suffices. A zero span needs no pair.
    """
    if type(diameter) is not int and not isinstance(diameter, F):
        raise TypeError("use an integer or Fraction diameter")
    if diameter < 0:
        raise ValueError("diameter must be nonnegative")
    t = _positions(dates)
    best, pair = F(0), None
    if diameter:
        for j in range(2, len(t)):
            for i in range(j - 1):
                if t[i] == t[j]:
                    return None, (i, j)
                required = F(diameter) * (j - i - 1) / (2 * (t[j] - t[i]))
                if required > best:
                    best, pair = required, (i, j)
    return best, pair
