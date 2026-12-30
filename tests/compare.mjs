// Read the exact oracle's cases in one batch. Inspect every center pair.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { rails } from "../src/rails.mjs";

const cases = JSON.parse(readFileSync(0, "utf8"));
assert.equal(cases.length, 1864);
let largest = 0;
for (const [x, diameter, optimum] of cases) {
  const p = rails(x, { diameter, tolerance: 1e-8 });
  assert.equal(p.status, "placed");
  let movement = 0;
  const y = x.map((a, i) => a + p.dx[i]);
  for (let i = 0; i < x.length; ++i) {
    movement = Math.max(movement, Math.hypot(y[i] - x[i], p.dy[i]));
    for (let j = 0; j < i; ++j) {
      assert(Math.hypot(y[i] - y[j], p.dy[i] - p.dy[j]) >= diameter - 1e-7);
    }
  }
  assert(Math.abs(p.movement - movement) <= 1e-7);
  const error = Math.abs(movement - optimum);
  assert(error <= 1e-7, JSON.stringify({ x, diameter, movement, optimum }));
  largest = Math.max(largest, error);
}
console.log(`${cases.length} JavaScript comparisons, largest movement error ${largest}`);
