# What Lean checks

[Rails.lean](Rails.lean) proves 22 statements about the real-valued geometry and the optimality test in the [two-row argument](../docs/method.md).

| Statements | Scope |
| --- | --- |
| `uncross`, `min_gap`, `skip_gap`, `adjacent`, `nonadjacent` | One exchange, the two necessary gap inequalities and the pairwise separation consequences |
| `path_cost`, `balance`, `gap_after_shifting` | The endpoint bound, centering a schedule and preserving its gaps |
| `tied_anchor` | If two centers start together and finish at distance at least $c$, one must move at least $c/2$ |
| `constant_support`, `step_support`, `skip_support`, `active_support` | How supporting lines pass through extensions and a maximum |
| `upper_support`, `lower_support`, `optimal`, `optimum_at_gap` | A proposed gap beats or ties any other allowed gap under the stated support and sign hypotheses |
| `half_even`, `half_odd`, `half_fit` | The endpoint inequalities for the [half-diameter width test](../docs/method.md#how-wide-must-the-timeline-be) |
| `triple_bound` | A lower bound for [three freely moving centers](../docs/method.md#where-two-rows-lose), given the two distance inequalities |
| `free_pair` | The inequality used for one pair of dots in the [93-dot lower bound](../docs/method.md#a-certificate-for-93-free-heights). The Python checker supplies the coefficients and propagates the bounds. |

`optimum_at_gap` takes the supporting lines and inequalities as inputs. The [written argument](../docs/method.md) connects the finite paths, sweeps, envelope construction and recovery of the optimal rational gap. The [tests](../tests/exact.py) separately check the implementations and release dates. The Lean file proves no claim about the execution of Python or JavaScript.

## Replay

Install Lean and Lake via elan. From this directory, with Python 3.10+ available, run

```sh
lake exe cache get Mathlib.Data.Real.Sqrt Mathlib.Tactic.Linarith Mathlib.Tactic.Ring Mathlib.Tactic.Positivity
python3 -BS check.py
```

The [toolchain](lean-toolchain) and [manifest](lake-manifest.json) pin Lean and mathlib 4.19.0. Initial setup needs network access unless the toolchain and dependencies are already available. The cache download avoids building the imported mathlib modules from source.

The [checker](check.py) compares the theorem names to the [audit list](Audit.lean), runs `lake build` and verifies the output of `#print axioms`. It allows only `propext`, `Classical.choice` and `Quot.sound`. The expected last line is `Verified 22 declarations`.
