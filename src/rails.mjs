// Dotrow by Nick Oak · https://polyformproject.org/licenses/noncommercial/1.0.0
// Two alternating horizontal lanes for equal marks. Movements are
// measured from fixed anchors. Tied positions are allowed.
function deficit(x, c, z, forward) {
  let best = 0,
    slope = 0,
    p = 0,
    q = 0,
    mp = 0,
    mq = 0;
  for (let i = 1; i < x.length; i++) {
    let v = p + (z - (x[i] - x[i - 1])),
      m = mp + 1;
    if (i > 1) {
      const u = q + (c - (x[i] - x[i - 2]));
      if (u > v || (u === v && mq > m)) {
        v = u;
        m = mq;
      }
    }
    if (v < 0) {
      v = 0;
      m = 0;
    }
    if (v > best || (v === best && m > slope)) {
      best = v;
      slope = m;
    }
    q = p;
    p = v;
    mq = mp;
    mp = m;
    if (forward) forward[i] = v;
  }
  return { best, slope };
}

export function rails(anchors, { diameter = 7, tolerance = 1e-7 } = {}) {
  if (!(Number.isFinite(diameter) && diameter >= 0 && diameter <= 1e100))
    throw new RangeError("Include any padding in a finite nonnegative diameter");
  if (!(Number.isFinite(tolerance) && tolerance > 0))
    throw new RangeError("Use a positive tolerance");
  // Array.from silently treats a scalar or missing length as zero marks.
  const iterable = typeof anchors !== "string" && typeof anchors?.[Symbol.iterator] === "function";
  if (!iterable && !(anchors && typeof anchors === "object" &&
      Number.isSafeInteger(anchors.length) && anchors.length >= 0))
    throw new TypeError("Use an array-like object or iterable of numeric anchors");
  const input = Array.from(anchors);
  if (input.some((x) => !Number.isFinite(x) || Math.abs(x) > 1e100))
    throw new RangeError("Invalid anchor");
  const order = input.map((_, i) => i).sort((i, j) => input[i] - input[j] || i - j);
  const x = order.map((i) => input[i]),
    c = diameter,
    n = x.length;
  // A rounded gap can fool both the optimizer and its final check. Screen
  // the working scale independently. A pair difference spans at most twice
  // the largest anchor magnitude plus a full row of required gaps.
  const resolution = n < 2 || c === 0
    ? 0
    : Number.EPSILON * (2 * Math.max(Math.abs(x[0]), Math.abs(x[n - 1])) + (n - 1) * c);
  // D(z) has nonnegative integer slopes. Once the active slope is at
  // least one, slope*D(z)-z is nondecreasing, including jumps at ties.
  let a = 0,
    b = c;
  const atEnd = deficit(x, c, c);
  if (atEnd.best * atEnd.slope <= c) a = c;
  else {
    for (let k = 0; k < 72 && b - a > tolerance / (2 * Math.max(n, 1)); k++) {
      const z = a + (b - a) / 2;
      if (z === a || z === b) break;
      const { best, slope } = deficit(x, c, z);
      if (slope * best >= z) b = z;
      else a = z;
    }
  }
  const z = b;
  const forward = new Float64Array(n),
    dx = new Float64Array(n),
    dy = new Float64Array(n);
  const { best } = deficit(x, c, z, forward);
  const h = 0.5 * Math.sqrt((c - z) * (c + z));
  let next = 0,
    second = 0,
    movement = 0,
    violation = 0;
  for (let k = n - 1; k >= 0; k--) {
    const back = Math.max(
      0,
      k + 1 < n ? next + (z - (x[k + 1] - x[k])) : 0,
      k + 2 < n ? second + (c - (x[k + 2] - x[k])) : 0,
    );
    const i = order[k];
    // Midpoint of the leftmost and rightmost optimal horizontal placements.
    dx[i] = (forward[k] - back) / 2;
    dy[i] = h && (k % 2 ? -h : h);
    movement = Math.max(movement, Math.hypot(dx[i], dy[i]));
    // Even rounding away from a neighbor can cost more than the reported move.
    const realized = (x[k] + dx[i]) - x[k];
    violation = Math.max(violation, Math.abs(realized - dx[i]));
    second = next;
    next = back;
  }
  // Sorted, alternating centers. The adjacent and skip-one tests imply all others.
  for (let k = 1; k < n; k++) {
    const i = order[k],
      j = order[k - 1];
    // Check the coordinates a chart actually draws. Large absolute
    // positions can erase a small shift when it is added to the anchor.
    const here = x[k] + dx[i];
    const gap = here - (x[k - 1] + dx[j]);
    violation = Math.max(violation, -gap, c - Math.hypot(gap, 2 * h));
    if (k >= 2)
      violation = Math.max(violation, c - (here - (x[k - 2] + dx[order[k - 2]])));
  }
  return {
    dx,
    dy,
    movement,
    violation,
    resolution,
    height: h,
    gap: z,
    horizontal: best / 2,
    status: resolution <= tolerance && violation <= tolerance ? "placed" : "unresolved",
  };
}
