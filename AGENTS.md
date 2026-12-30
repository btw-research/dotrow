# Working with Dotrow

Use [`rails`](src/rails.mjs) to separate equal dots on two symmetric rows
while minimizing the largest movement from a date. Pass local pixel
coordinates. The offsets follow input order, including ties.
See the [types](src/rails.d.mts) and [three-dot example](README.md#try-your-own-dates).

[Choose a movement budget](APPLICATIONS.md#check-the-movement-budget) and use the
[release dates](examples/releases.json) for a real input.
Node resolves the package and type declarations through [package.json](package.json) at the root.

## Check the layout and demo

Use Node.js 22 and Python 3.10 or later from the repository root.
The checks run offline with the standard libraries. They print results
and leave the demo unchanged.

```sh
node --test tests/layout.test.mjs
node --test tests/chart.test.mjs
python3 -BS tests/exact.py
python3 -BS docs/render.py --check
```

Expect seven passing layout tests, one passing chart test,
2,008 exact comparisons and 1,864 JavaScript
comparisons with movement error at most `1e-7`. The last command checks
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

## Check the limits

Only draw offsets from a `placed` result. In the [precision test](tests/layout.test.mjs),
`rails([1e16, 1e16], { diameter: 2.5 })` returns `unresolved`.
At that scale a 1.25-pixel shift rounds to 2, so `violation` is 0.75.
Translate the dates to local pixels before calling `rails`. A passing
`resolution` check gives no guarantee on accumulated roundoff.
Centers can extend beyond the timeline. The [chart test](tests/chart.test.mjs)
forces a failed placement. The demo should clear all drawings and recover
on the next valid input.

[Lean](formal/README.md) checks 17 statements about separation, movement
and optimality given supporting lines and inequalities. The
[derivation](docs/method.md) connects them to the solvers.
[Replay](tests/exact.py) checks finite cases and measures the JavaScript
layouts. The proofs do not certify the Python or JavaScript programs.

See [NOTICE](NOTICE) and [LICENSE](LICENSE) for reuse. Follow
[CITATION.cff](CITATION.cff) to cite Dotrow and the Rust dates separately.
