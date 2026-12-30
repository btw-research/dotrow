# How far must the farthest dot move?

Start with $n\ge 1$ anchors $(x_i,0)$ in nondecreasing order. Repeated coordinates are allowed. Each center can move horizontally and must finish at height $h$ or $-h$ for one common $h\ge0$. Every pair of centers must be at least $c\ge0$ apart. Touching is allowed. The cost is the largest Euclidean distance from an anchor to its own final center.

**Two-row theorem.** Some optimal drawing preserves anchor order and alternates rows. Its minimum squared cost is

$$
\min_{0\le z\le c} \frac{c^2+D(z)^2-z^2}{4}.
$$

$D(z)$ measures how much horizontal space the worst stretch of anchors is missing. Its graph has at most $n$ linear pieces. For rational inputs, [the envelope algorithm](../src/envelope.py) finds the full graph, the exact squared minimum, the squared row height and all horizontal offsets in $O(n\log(n+1))$ arithmetic operations using $O(n)$ space. This counts arithmetic operations, so the cost of large integers matters separately.

To try it, use sorted integers or Python `Fraction` values for the anchors and the diameter. From the repository root, run

```sh
PYTHONPATH=src python3 -BS - <<'PY'
from envelope import optimum
from two_rows import check

x = [0, 3, 6]
p = optimum(x, 5)
print(p.gap, p.height2, p.motion2)  # 4 9/4 13/4
print(check(p, x, 5))               # True
PY
```

Add `p.offsets` to the corresponding anchors and alternate the signs of the square root of `p.height2`. The function `envelope.frontier` returns all segments of $D$ in increasing gap order.

## Why alternating rows suffice

Heights above $c/2$ can be reduced to $c/2$ without a collision. At any remaining height let $z=\sqrt{c^2-4h^2}$. Every point pays the same vertical cost. If two anchors $a\le b$ go to horizontal positions $v\ge u$, exchange the destinations. Both new horizontal errors are bounded by $\max(|a-v|,|b-u|)$. Repeating the exchange gives a sorted assignment.

Write the sorted final positions as $p_i$. They must satisfy

$$
p_{i+1}-p_i\ge z,\qquad p_{i+2}-p_i\ge c.
$$

The first inequality uses the largest possible vertical separation, $2h$. The second holds because two of every three points share a row. Conversely, alternate the signs of $h$. The first inequality covers neighbors and the second covers every other pair by monotonicity.

## What one scan tells us

Consider any forward path from $i$ to $j$ taking $m$ single steps and $k$ double steps. The gaps add up. Its endpoints need a span of at least $mz+kc$. Define

$$
D(z)=\max_{\text{paths }i\to j}\bigl(mz+kc-(x_j-x_i)\bigr).
$$

Include empty paths, so $D\ge0$. The two endpoints together must make up the missing distance. At least one must shift by $D/2$ on a path attaining the maximum.

This bound is attainable. Let $f_j$ be the maximum deficit of a path ending at $j$. At each index take the maximum of zero and the applicable terms

$$
f_{j-1}+z-(x_j-x_{j-1}),\qquad f_{j-2}+c-(x_j-x_{j-2}).
$$

Then $p_j=x_j+f_j-D/2$ meets the gap inequalities, and $0\le f_j\le D$. Reversing and reflecting gives another such drawing. Averaging their horizontal positions preserves the inequalities and the error bound. This explains the two scans in [the JavaScript implementation](../src/rails.mjs). Adding $h^2$ to $(D/2)^2$ gives the theorem's objective.

## All heights in one graph

Every path gives a line of slope $m$ between 0 and $n-1$. Only the largest intercept at each slope can matter. Fix a span of $t=j-i$ indices. Its required length equals

$$
tc/2+m(z-c/2).
$$

For $2z\ge c$, the largest requirement comes from using only single steps. For $2z\le c$, take as many double steps as possible. That leaves at most one single step, which can go last. A scan with only double steps gives the best slope-zero line. Appending one single step in every possible final position gives the best slope-one line.

For the paths made only of single steps, split the anchors into consecutive halves $L,H$. Compute the envelopes inside each half recursively. The largest deficit of a crossing path is

$$
\max_{i\in L}(x_i-iz) + \max_{j\in H}(jz-x_j).
$$

Build each of these two upper envelopes from lines in increasing slope order. Keep a stack of lines and the gaps where they become optimal. For equal slopes keep the larger intercept. If the new line meets the last line before or at the start of its interval, pop that last line and repeat. Each line enters and leaves at most once.

Merge the breakpoint lists to add the two envelopes. Each resulting line represents a real crossing path. Merge the crossing lines and the two recursive lists by slope, then use the stack rule again. Work is linear per level. Depth-first live storage is bounded by the sum of geometrically decreasing subproblem sizes. Finally merge in the two lines for paths with double steps and clip to $[0,c]$.

On a piece $D=mz+b$, check both endpoints and any interior stationary point $-mb/(m^2-1)$ for $m>1$. The remaining pieces have a linear or concave squared cost. All candidates and horizontal offsets are rational for rational inputs. The final vertical coordinate may require a square root.

## Checking a proposed optimum

At gap $z$, let $m$ and $q$ be the smallest and largest slopes of paths attaining $D=D(z)$. The scan can keep both when breaking ties. The following two conditions suffice for a global minimum.

- Either $z=0$ or $mD\le z$.
- Either $z=c$ or both $q\ge1$ and $z\le qD$.

For $w=z+s>z$, the active line gives $D(w)\ge D+qs$. The increase in four times the squared cost is at least $2(qD-z)s+(q^2-1)s^2\ge0$.

For $0\le w=z-s<z$, use $D(w)\ge D-ms$. When $m=0$, $D(w)\ge D$ already suffices. For $m\ge1$ and $D-ms\ge0$, the increase is at least $2(z-mD)s+(m^2-1)s^2\ge0$. Otherwise $D^2\le mDs\le zs\le z^2-w^2$, which gives the same conclusion. [Lean checks this implication](../formal/README.md) given the supporting lines and inequalities.

At a positive interior minimum the one-sided derivatives force both tests. At zero with $c>0$, a flat initial deficit would allow a decrease in cost. On positive gaps the test $qD\ge z$ first fails wherever $q=0$. Once $q\ge1$, the difference $qD-z$ has slope $q^2-1\ge0$ on each piece and only jumps upward. This permits bisection.

For integer input the intersections have denominator at most $n$ and stationary points at most $n^2$. The first minimizing gap therefore has denominator at most $n^2$. Two distinct fractions with that bound differ by at least $1/n^4$. [The integer solver](../src/two_rows.py) narrows a bracket below that width, recovers the closest such fraction to its midpoint and checks the slope conditions. The JavaScript solver stops at a numerical tolerance or a limit of 72 iterations.

## The crowded timeline

The [crowded preset](index.html) has 129 dates spanning 320 pixels and a diameter of 13. Some row contains 65 centers, so its span is at least 832. The largest horizontal shift is at least 256.

At $z=13/2$, use centers equally spaced from $-256$ through $576$. [The replay](../tests/exact.py) checks that their shifts are all within 256 pixels of the dates. The squared height is $507/16$ and the squared cost is $256^2+507/16=1049083/16$.

Smaller gaps would increase the height with no way to improve the 256-pixel bound. Larger gaps need a span of at least $128z$. Their squared cost is at least $((128z-320)^2+169-z^2)/4$, which increases from the attained value for $z\ge13/2$.

## Where two rows lose

Take anchors $0,4,8$ and diameter 5. Then $D(z)=\max(0,2z-8)$. The objective decreases up to $z=5$ and gives a minimum movement of **1**. If heights can vary between dots, use offsets

$$
(-360,-81)/410,\qquad (0,369)/410,\qquad (360,-81)/410.
$$

Every offset has length **0.9**. Neighboring centers are exactly 5 apart. The example establishes a strict improvement without assuming that 0.9 is the unrestricted minimum. The three-point geometry has a [precedent in Acharyya et al.](https://arxiv.org/abs/2208.13865).

[Examples and replay](../README.md) · [Related work and terms](../NOTICE)
