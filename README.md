# Dotrow

Chart developers can turn dates into two symmetric rows of equal circles that do not overlap. Dotrow finds how little the farthest circle has to move and how wide to make the axis.

## Why this exists

A timeline can have plenty of white space and still hide events in one busy week. On a chart of 129 Rust releases, two versions on the same day set the minimum movement. But **six releases in 65 days** set the required width.

For eight-pixel dots and a four-pixel [movement budget](APPLICATIONS.md#check-the-movement-budget), **951 pixels** of axis are enough. [One pixel less fails](evidence/widths.csv). Keeping every dot directly above or below its date takes 1,717 pixels on two rows.

## What's inside

- [JavaScript layout](src/rails.mjs) with [TypeScript types](src/rails.d.mts). Give it pixel positions and a diameter. Get offsets and a placement status.
- [Offline demo](docs/index.html) with [129 Rust releases](examples/releases.json) and a [chart test](tests/chart.test.mjs).
- [Exact Python solvers](docs/method.md) for [integers](src/two_rows.py) and [fractions](src/envelope.py), plus [comparisons](tests/exact.py) with the JavaScript results.
- [Width calculator](src/width.py), [comparisons](evidence/README.md) with fixed dates and one row, and a [check](experiments/free.py) on what two rows cost compared with freely moving dots.
- [Lean proofs](formal/README.md) of geometry, conditional optimality and a lower bound for free movement. The programs have separate tests.

## Two dots, one date

Rust 1.22.0 and 1.22.1 were [announced together](https://blog.rust-lang.org/2017/11/22/Rust-1.22/). Draw an eight-pixel dot for each release and one disappears behind the other.

![Two Rust releases coincide on 22 November 2017. Moving each center four pixels in opposite directions leaves the dots touching at the original date.](docs/shared-date.svg)

To separate their centers by eight pixels, at least one dot has to move four. **Can we fit all 129 releases without moving any dot farther?**

Yes. Alternate the centers between two rows. The vertical separation lets consecutive dots sit closer together horizontally. Two steps return to the original row, so together they must span at least a diameter. Save [the standalone demo](docs/index.html) and open it in a browser. Try **The shared date**, then **Too crowded**. The page works offline.

## Try your own dates

With Node.js 22, paste this into a shell in the repository root. The [module](src/rails.mjs) takes local pixel coordinates and has no dependencies.

```sh
node --input-type=module <<'JS'
import { rails } from "./src/rails.mjs";

const dates = [0, 3, 6];
const layout = rails(dates, { diameter: 5 });

if (layout.status === "placed" && layout.movement <= 2) {
  console.log(layout.movement.toFixed(3)); // 1.803
  const points = dates.map((anchor, i) => ({
    anchor,
    x: anchor + layout.dx[i],
    y: layout.dy[i],
  }));
  console.table(points);
} else {
  console.log("Try a wider timeline or smaller dots.");
}
JS
```

Expect **1.803 pixels** and three points. The centers land near $(-1,1.5)$, $(3,-1.5)$ and $(7,1.5)$. Keeping every dot directly above or below its date would cost 2 pixels. So would putting them all on the baseline.

## Use it in a chart

[Check the movement budget](APPLICATIONS.md#check-the-movement-budget) before drawing. Map each timestamp to a local pixel coordinate. Choose the diameter, including padding, and the maximum displacement you can tolerate. Draw a short line from each date to its displaced center. If the date must stay at exactly the same horizontal position, use a vertical stack instead.

The offsets come back in input order, even for ties or unsorted data. Include any padding in `diameter` (default 7). `movement` is the largest Euclidean offset. The example sets a two-pixel budget.

The [comparison loop](tests/compare.mjs) shows how to check every pair of centers with `Math.hypot`. Check each point’s distance from its date separately. A drawing can have perfect clearance and still exceed your budget. Reject any layout whose status is `unresolved`.

Use the [width calculator](APPLICATIONS.md#choose-an-axis-width) to find the first whole-pixel span for your budget. To decide whether the restriction to two rows matters, see the [free-height comparison](APPLICATIONS.md#allow-each-dot-its-own-height).

## Results on a release timeline

For eight-pixel markers on the 960-pixel Rust timeline, the largest move is **4 px**. The shared date forces that much motion even if you let every center move freely. This gives a direct comparison with the best possible drawing at this width.

How much can we shorten the axis? These are the [least whole-pixel widths](evidence/README.md#minimum-axis-widths) for the same four-pixel budget. The dates cover the same 3,863 days in both rows.

| Rust versions | Two symmetric rows | Two rows with fixed dates | One row on the axis |
|---|---:|---:|---:|
| All 129 | 951 | 1,717 | 1,902 |
| 93 ending in `.0` | 364 | 373 | 728 |

Removing the patch releases leaves most of the dates. It also removes the cluster that sets the width. On the shorter list the whole timeline sets the limit. The widths describe the date axis. Leave room for displaced dots at either end.

At 320 pixels with a 13-pixel diameter the same data need **256.06 px** of movement on two rows. At least one row holds 65 releases. Their centers span at least $64 \times 13 = 832$ pixels, so one must shift at least 256 pixels horizontally. [Check the exact cost](docs/method.md#the-crowded-timeline). A wider chart or several shorter timelines would work better.

## Why four pixels suffice

Put the rows at heights $\pm\sqrt{12}$ and alternate between them. A horizontal step of 4 gives consecutive centers a distance of $\sqrt{4^2+4\cdot12}=8$. Centers two places apart already span at least 8 horizontally.

Start each dot 2 pixels left of its date. Work from left to right, nudging each new dot right just enough to leave a 4-pixel horizontal gap from the previous center. On [these release dates](examples/releases.json), every horizontal shift stays within 2 pixels of the original date. The largest movement is therefore $\sqrt{2^2+12}=4$. The shared date proves that **even a drawing free to use any height cannot improve this example**.

**Why 951?** For this budget, every block of dates must span at least 4 pixels per step, minus 4 pixels for the two endpoint shifts together. [This condition is exact](docs/method.md#how-wide-must-the-timeline-be), even if you choose a different height. Rust 1.26.1 through 1.28.0 give five steps in 65 days, requiring 16 pixels. The width must reach $16 \times 3863 / 65$, just over 950. At 951 every block passes. The demo can choose a different height with the same maximum. The [general argument](docs/method.md) explains why an optimal two-row drawing can always alternate.

The [exact solver](src/envelope.py) finds the minimum squared movement for rational inputs in $O(n \log(n+1))$ arithmetic operations. [Lean](formal/README.md) checks 22 supporting statements about separation, movement and the conditions that certify an optimum. The derivation connects the statements to the algorithms. Neither program is formally verified.

## Where two rows lose

On the three dates in the quick start, [freely chosen heights](docs/method.md#where-two-rows-lose) reduce the minimum from about 1.803 pixels to **1.6**. On the [93-release timeline at 640 pixels](evidence/README.md#a-drawing-with-variable-heights) they save only about 0.0102 pixels. A budget of 1.98 pixels distinguishes the two models even there. Dotrow allows centers beyond the ends of the timeline. It has no model of a viewport, text labels or line crossings.

Use the offsets only on `placed`. The result is `unresolved` if either of two checks exceeds `tolerance` (default `1e-7`).

- `violation` measures the largest observed error in ordering, clearance or adding a horizontal shift to its anchor.
- `resolution` screens the coordinate scale. For $n$ markers of diameter $c$ and largest absolute anchor $M$, it is `Number.EPSILON` times $2M+(n-1)c$. It is zero for fewer than two markers or zero diameter.

Subtracting large coordinates can hide a small overlap from both the solver and the clearance check. Work in local pixels. The scale check can conservatively decline a layout, and passing it gives no rigorous bound on accumulated roundoff. For an exact result, use the [rational solver](docs/method.md) with integers or fractions.

## Replay

Use Node.js 22 and Python 3.10+ from the repository root. These checks run offline with their standard libraries. See [AGENTS.md](AGENTS.md) for a changed input and the expected precision failure.

```sh
node --test tests/layout.test.mjs
node --test tests/chart.test.mjs
python3 -BS tests/exact.py
python3 -BS tests/test_width.py
python3 -BS experiments/free.py
python3 -BS docs/render.py --check
```

- [Eight JavaScript tests](tests/layout.test.mjs) include the three presets, lost precision and 1,000 seeded examples.
- [Two chart tests](tests/chart.test.mjs) check recovery after a failed layout and reject invalid positions and overlaps before drawing.
- [The exact replay](tests/exact.py) checks 2,008 cases by brute force. For 332 of them it also considers every distinct anchor order, row assignment up to reflection, and the continuous range of heights. It then checks 16 Rust timelines and compares [1,864 JavaScript layouts](tests/compare.mjs) with exact minima within `1e-7`. It measures every pair in each of those drawings.
- [Width tests](tests/test_width.py) check the exact boundary and one pixel less. [Rebuild the table](evidence/README.md) to compare methods. Change the input with the [agent guide](AGENTS.md).
- [The page check](docs/render.py) compares the standalone demo with its inputs. Omit `--check` to rebuild `docs/index.html`. [Lean checks 22 supporting statements](formal/README.md) separately.

The data come from [The Rust Project’s release notes at tag 1.93.0](https://github.com/rust-lang/rust/blob/1.93.0/RELEASES.md). We use stable 1.x headings through 2025 and map the 3,863 days from 15 May 2015 through 11 December 2025 to the selected width. For a source check, save the [raw notes](https://raw.githubusercontent.com/rust-lang/rust/1.93.0/RELEASES.md) separately and run `python3 -BS docs/check_dates.py RELEASES.md`. It checks the source digest and reconstructs both series.

## Credits and terms

Nick Oak directed the engineering review. OpenAI Codex agents helped develop the geometry, code, proofs, experiments and writing. [Citation](CITATION.cff) · [Attribution and prior work](NOTICE)

The software, including Lean sources, is source-available under [PolyForm Noncommercial 1.0.0](LICENSE). Original prose, figures and calculated tables are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material retains its own terms.

The software terms cover copied code snippets. Universities have permission regardless of funding source. When distributing software, pass on the terms or their URL and any required notices. See [NOTICE](NOTICE) for attribution and reuse.

For [commercial software licensing](https://github.com/btw-research/dotrow/issues), post only a non-confidential request to connect.
