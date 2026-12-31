# Will the dots fit?

## Check the movement budget

You have a timeline, a diameter including any padding and a maximum distance a dot can move from its date. Map dates to local pixel coordinates. The dots must be equal and may touch. Allow horizontal shifts and two symmetric rows whose height can vary.

Run [the three-date example](README.md#try-your-own-dates) with [`rails`](src/rails.mjs). At diameter 5, the largest move is about 1.803 pixels. That fits a two-pixel budget. Change the dates to `[0, 0]` and the minimum becomes 2.5. Together the dots must move at least one diameter. Opposite shifts of 2.5 pixels suffice. Widening the chart cannot separate two identical dates. Try smaller dots or group those events.

Draw only if `status` is `placed`, `movement` is within budget and the pairwise [clearance check](tests/compare.mjs) passes at your precision. Treat `unresolved` as inconclusive. For an exact decision on rational inputs, compare the [exact squared movement](docs/method.md) with the square of your budget.

The [timeline replay](tests/exact.py) checks the [Rust dates](examples/releases.json). At 960 pixels, eight-pixel dots need at most four pixels of movement. The shared date proves that bound is tight.

If every dot must stay exactly above its date, choose a vertical stack. This layout can move dots sideways and leaves clipping and label placement to the chart.
## Choose an axis width

You have to fit a release history into a dashboard. The axis can grow to 1,000 pixels. May eight-pixel dots move up to four pixels from their dates without overlapping? Give [the width calculator](src/width.py) the sorted day offsets. Run this from the repository root.

```sh
PYTHONPATH=src python3 -BS - <<'PY'
import json
from pathlib import Path
from width import minimum_width, half_diameter

dates = json.loads(Path("examples/releases.json").read_text())["rust-2015-all"]["positions"]
print(minimum_width(dates, diameter=8, budget=4, max_width=1000))
length, (first, last) = half_diameter(dates, 8)
print(length, last - first + 1, dates[last] - dates[first])
PY
```

Expect `951` and `61808/65 6 65`. Six releases in 65 days force the width. At 950 pixels their dates span less than the 16 pixels those dots need even with the allowed shifts. [The calculation](docs/method.md#how-wide-must-the-timeline-be) checks every block, including ties.

Change the maximum to 950 and the first answer becomes `None`. That means no solution **within this limit**. If the dots must keep their exact horizontal coordinates, use the [fixed-coordinate comparison](evidence/README.md#minimum-axis-widths). It needs 1,717 pixels. In either case allow extra space for the end circles, ticks and labels.

## Allow each dot its own height

A designer can vary the heights of the dots and wants to keep each move within 1.98 pixels. On [93 Rust releases](examples/releases.json) over 640 pixels with diameter 8, the best two-row drawing needs about 1.9806274 pixels. A [saved drawing](evidence/free640.csv) with varying heights meets the budget.

Run `python3 -BS experiments/free.py`. It checks all 4,278 pairs and proves that the least possible movement lies in **(1.970450, 1.970453]** pixels. The [lower bound](docs/method.md#a-certificate-for-93-free-heights) rules out even a completely different drawing at 1.970450. The same coordinates give no guarantee after a resize. For other dates, use the two-row solution as a feasible starting point. The free-height checker certifies one layout and supplies no general optimizer.
