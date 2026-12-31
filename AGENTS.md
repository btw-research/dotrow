# Working with Dotrow

Two events on the same date can look like one. If a chart may move
their dots, decide how far it can move them and how wide the axis can be.
Use [`rails`](src/rails.mjs) to place equal dots on two symmetric rows
while minimizing the largest movement. The offsets follow input order,
including ties.
See the [types](src/rails.d.mts) and [three-dot example](README.md#try-your-own-dates).

[Choose a movement budget](APPLICATIONS.md#check-the-movement-budget) and use the
[release dates](examples/releases.json) for a real input.
To [size the axis](APPLICATIONS.md#choose-an-axis-width) before drawing,
use [width.py](src/width.py). For a comparison with variable heights,
[free.py](experiments/free.py) verifies one saved 93-dot drawing.

## Use the module elsewhere

Use Node.js 22. From another JavaScript project, run
`npm install --offline --ignore-scripts --no-audit --no-fund /absolute/path/to/dotrow`
with your local checkout path. In an ES module, import
`{ rails }` from `"dotrow"` and use the same options as in the
[README](README.md#try-your-own-dates). The [package](package.json)
includes types for TypeScript consumers. The standalone alternative
is to import [rails.mjs](src/rails.mjs) directly.

Supply an array-like object or a finite iterable of local pixel coordinates.
Numbers must be finite with magnitude at most `1e100`. Keep the diameter
nonnegative and within the same limit. The default diameter is 7.
A generator is consumed once. Save the anchors in an array if you need
them again. Passing a set removes duplicate dates before the call.

For anchor `a[i]`, the center is `(a[i] + dx[i], dy[i])`. Check
`Math.hypot(dx[i], dy[i])` against the budget and check the distance
between every pair of centers against the diameter, allowing your stated
tolerance. Repeat after any scaling or rounding for display. The
[chart](docs/chart.js) performs these checks in its own coordinates.

## Check the layout and demo

Use Node.js 22 and Python 3.10 or later from the repository root.
The checks run offline with the standard libraries. They print results
and leave the demo unchanged.

```sh
node --test tests/layout.test.mjs
node --test tests/chart.test.mjs
python3 -BS tests/exact.py
python3 -BS tests/test_width.py
python3 -BS experiments/free.py
python3 -BS docs/render.py --check
```

Expect eight passing layout tests, two passing chart tests,
2,008 exact comparisons and 1,864 JavaScript
comparisons with movement error at most `1e-7`. The four width tests include
1,512 small comparisons. The free-height check verifies 4,278 distances.
The last command checks
that [the demo](docs/index.html) matches its inputs. After changing the
library, chart, template or dates, rebuild it with `python3 -BS docs/render.py`.

For anchors `[0, 3, 6]` and diameter 5 the largest movement rounds to
1.803 pixels. Change the dates in the three-dot example to `[0, 0]`.
Two touching dots need 5 pixels of separation, so expect `movement`
of 2.5. Inspect the returned layout directly since the example only
prints points for movements up to 2 pixels.

For the original dates the [exact example](docs/method.md) gives a squared
movement of `13/4`. Use sorted integers with [two_rows.py](src/two_rows.py)
or sorted integers and fractions with [envelope.py](src/envelope.py).

Use `PYTHONPATH=src` for Python imports from the root. To [replay the
width table](evidence/README.md#minimum-axis-widths), run
`python3 -BS experiments/widths.py`. Use sorted integer or Fraction
dates, a nonnegative rational diameter and budget and a nonnegative integer
width limit. `minimum_width` searches from zero through that limit.
`half_diameter` returns the exact required span and the indices of a
limiting block for the special budget of half a diameter. Three dates
at the same position cannot fit that budget for any positive diameter.
The width is the span between the first and last dates. Reserve margins
for displaced centers and dot radii.

## Check the limits

Only draw offsets from a `placed` result. In the [precision test](tests/layout.test.mjs),
`rails([1e16, 1e16], { diameter: 2.5 })` returns `unresolved`.
At that scale a 1.25-pixel shift rounds to 2, so `violation` is 0.75.
Translate the dates to local pixels before calling `rails`. A passing
`resolution` check gives no guarantee on accumulated roundoff.
Centers can extend beyond the timeline. The [chart test](tests/chart.test.mjs)
forces a failed placement. The demo should clear all drawings and recover
on the next valid input.

[Lean](formal/README.md) checks 22 statements about separation, movement
and optimality given supporting lines and inequalities. The
[derivation](docs/method.md) connects them to the solvers.
[Replay](tests/exact.py) checks finite cases and measures the JavaScript
layouts. The proofs do not certify the Python or JavaScript programs.

See [NOTICE](NOTICE) and [LICENSE](LICENSE) for reuse. Follow
[CITATION.cff](CITATION.cff) to cite Dotrow and the Rust dates separately.
