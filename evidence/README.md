# Width and movement checks

The only dated input is [the release series](../examples/releases.json). [Source check](../docs/check_dates.py) · [Attribution](../NOTICE). Spans and movements are in pixels. The dates run over 3,863 days and the plot can extend beyond the axis endpoints.

## Minimum axis widths

[widths.csv](widths.csv) records each method at its least feasible integer width and one pixel below it. Run from the repository root with Python 3.10 or newer.

```sh
python3 -BS experiments/widths.py > widths.tmp
diff -u evidence/widths.csv widths.tmp
```

The output has 24 rows. Each of two series and two diameters has three controls, each checked at two widths. The movement budget is half a diameter. `first`, `last` and `days` identify a block forcing the rational `minimum_span`. `width` is the integer trial. `fits` is 1 if that method fits. `two_row_motion2` always gives the exact optimal **squared** movement with free choice of the two symmetric row heights, including on rows for more restrictive controls.

- `two-rows` allows horizontal shifts and one common height above and below the axis. The [block condition](../docs/method.md#how-wide-must-the-timeline-be), binary search over the exact optimum and a fixed-height construction agree on the first feasible width.
- `fixed-x` locks each horizontal coordinate to its date. The rows can be one diameter apart. Every triple of dates must span at least a diameter.
- `baseline` allows only horizontal offsets. Each consecutive gap must reach the diameter.

[The experiment](../experiments/widths.py) checks every pair for each feasible construction. [The tests](../tests/test_width.py) also compare 1,512 searches with scans through widths 0 to 9. These are decisions for the stated geometry. They make no claim about label legibility.

## A drawing with variable heights

The [93 pairs of integer offsets](free640.csv) follow the `rust-2015-minor` order. Divide each number by one billion to get a pixel shift. Add the horizontal shift to the date scaled to 640 pixels. The vertical shift is measured from zero. Use diameter 8.

```sh
python3 -BS experiments/free.py
```

Expect a free minimum in **(1.970450, 1.970453]** pixels and a symmetric minimum near **1.9806274**. The [checker](../experiments/free.py) uses exact fractions for the decisions and rounds the last display only. It rejects the zero offsets and a budget too small for the recorded drawing.

The offsets come from a numerical search along neighboring dates. To provide slack, we enlarged the center coordinates by a factor of 1.0000000005 about zero before rounding the offsets to the nearest billionth. The search itself is unnecessary for replay. Check the drawing directly, then use the [separate lower bound](../docs/method.md#a-certificate-for-93-free-heights) to exclude **all** drawings at the lower budget. This is one certified instance. Dotrow does not provide a general free-height solver.
