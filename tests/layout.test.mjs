import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { rails } from "dotrow";

function close(a, b, eps = 1e-7) {
  assert(Number.isFinite(a) && Math.abs(a - b) <= eps, a + " is not close to " + b);
}

function checked(x, diameter) {
  const p = rails(x, { diameter });
  assert.equal(p.status, "placed");
  close(p.violation, 0);
  assert.equal(p.dx.length, x.length);
  assert.equal(p.dy.length, x.length);
  let movement = 0;
  for (let i = 0; i < x.length; i++) {
    close(Math.abs(p.dy[i]), p.height);
    movement = Math.max(movement, Math.hypot(p.dx[i], p.dy[i]));
    for (let j = 0; j < i; j++) {
      const gap = (x[i] + p.dx[i]) - (x[j] + p.dx[j]);
      assert(Math.hypot(gap, p.dy[i] - p.dy[j]) >= diameter - 1e-7);
    }
  }
  close(movement, p.movement);
  return p;
}

test("no movement for empty, isolated and already separated marks", () => {
  for (const x of [[], [6], [5, 10, 0]]) assert.equal(checked(x, 5).movement, 0);
  assert.equal(checked([6, 6, 6], 0).movement, 0);
  close(rails([0, 0]).movement, 3.5);
});

test("offsets stay in input order, including a tradeoff at an interior height", () => {
  const x = Object.freeze([6, 0, 3]);
  const p = checked(x, 5);
  close(p.movement, Math.sqrt(13) / 2);
  close(p.height, 1.5);
  close(p.gap, 4);
  close(p.horizontal, 1);
  [1, -1, 0].forEach((expected, i) => close(p.dx[i], expected));
  close(checked([0, 4, 8], 5).movement, 1);

  const kink = checked([0, 2, 9, 11], 6);
  close(kink.gap, 4.5);
  close(kink.height ** 2, 63 / 16);
  close(kink.movement ** 2, 11 / 2);
  [-1.25, 1.25, -1.25, 1.25].forEach((expected, i) => close(kink.dx[i], expected));
});

test("coincident marks force a gap on the same row", () => {
  const p = checked([3, 3, 3], 6);
  close(p.movement, Math.sqrt(15.75));
  close(p.dx[2] - p.dx[0], 6);
  const five = checked([0, 0, 0, 0, 0], 2);
  close(five.gap, 1);
  close(five.movement, Math.sqrt(19) / 2);
});

test("array-like and iterable anchors preserve order and distinguish empty from invalid", () => {
  for (const x of [{ length: 0 }, new Float64Array(), new Set()])
    assert.deepEqual(rails(x), rails([]));
  const values = [6, 0, 3];
  for (const x of [
    { 0: 6, 1: 0, 2: 3, length: 3 }, Float64Array.from(values), new Set(values), values.values(),
  ]) assert.deepEqual(rails(x), rails(values));
  for (const x of [9, {}, null, undefined, false, "", () => {}, { length: -1 }, { length: "0" }, { length: 0.5 }])
    assert.throws(() => rails(x), TypeError);
  for (const x of [{ length: 1 }, new Set(["1"]), new Float32Array([NaN])])
    assert.throws(() => rails(x), RangeError);
});

test("invalid inputs fail and lost precision prevents placement", () => {
  for (const diameter of [NaN, -1, Infinity, 1e101]) {
    assert.throws(() => rails([0], { diameter }), RangeError);
  }
  for (const tolerance of [0, -1, NaN, Infinity]) {
    assert.throws(() => rails([0], { tolerance }), RangeError);
  }
  for (const x of [NaN, 1e101, -Infinity]) assert.throws(() => rails([x]), RangeError);
  const p = rails([1e20, 1e20, 1e20], { diameter: 6 });
  assert.equal(p.status, "unresolved");
  assert(p.violation >= 6);
  // The two centers separate, but adding ±1.25 to these anchors gives ±2.
  const q = rails([1e16, 1e16], { diameter: 2.5 });
  assert.equal(q.status, "unresolved");
  close(q.violation, 0.75);
  // The true gap is 2^52 + 3/4. Subtraction rounds it to the diameter,
  // concealing a 1/4 deficit and a minimum movement of 1/8.
  const big = 2 ** 52;
  const rounded = rails([-0.75, big], { diameter: big + 1 });
  assert.equal(rounded.status, "unresolved");
  assert(rounded.resolution > 1e-7);
  // Same 1/4 deficit at a scale where it survives subtraction.
  close(checked([-0.75, 4], 5).movement, 0.125);
});

test("independent all-pairs check and reflection on 1,000 seeded inputs", () => {
  let seed = 20261220;
  function rand() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 2 ** 32;
  }
  for (let k = 0; k < 1000; k++) {
    const n = 2 + Math.floor(rand() * 19);
    const c = 1 + Math.floor(rand() * 12);
    const x = Array.from({ length: n }, () => Math.floor(rand() * 100));
    close(checked(x, c).movement, checked(x.map((v) => -v), c).movement);
  }
});

test("50,000 separated marks", () => {
  const x = Array.from({ length: 50000 }, (_, i) => i * 10);
  const p = rails(x, { diameter: 10 });
  assert.equal(p.status, "placed");
  assert.equal(p.movement, 0);
});

test("the three timeline presets", () => {
  const data = JSON.parse(readFileSync(new URL("../examples/releases.json", import.meta.url), "utf8"));
  for (const [series, width, diameter, expected] of [
    ["all", 960, 8, 4],
    ["minor", 640, 8, 1.98062738],
    ["all", 320, 13, Math.sqrt(1049083) / 4],
  ]) {
    const row = data["rust-2015-" + series];
    const x = row.positions.map((d) => (d * width) / row.domain[1]);
    close(checked(x, diameter).movement, expected);
  }
});
