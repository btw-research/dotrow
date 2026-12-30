# Will the dots fit?

## Check the movement budget

You have a timeline, a diameter including any padding and a maximum distance a dot can move from its date. Map dates to local pixel coordinates. The dots must be equal and may touch. Allow horizontal shifts and two symmetric rows whose height can vary.

Run [the three-date example](README.md#try-your-own-dates) with [`rails`](src/rails.mjs). At diameter 5, the largest move is about 1.803 pixels. That fits a two-pixel budget. Change the dates to `[0, 0]` and the minimum becomes 2.5. Together the dots must move at least one diameter. Opposite shifts of 2.5 pixels suffice. Widening the chart cannot separate two identical dates. Try smaller dots or group those events.

Draw only if `status` is `placed`, `movement` is within budget and the pairwise [clearance check](tests/compare.mjs) passes at your precision. Treat `unresolved` as inconclusive. For an exact decision on rational inputs, compare the [exact squared movement](docs/method.md) with the square of your budget.

The [timeline replay](tests/exact.py) checks the [Rust dates](examples/releases.json). At 960 pixels, eight-pixel dots need at most four pixels of movement. The shared date proves that bound is tight.

If every dot must stay exactly above its date, choose a vertical stack. This layout can move dots sideways and leaves clipping and label placement to the chart.
