import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";

const source = readFileSync(new URL("../docs/chart.js", import.meta.url), "utf8");

function chartWith(statuses) {
  const elements = Object.create(null);
  for (const id of [
    "series", "width", "size", "widthOut", "sizeOut", "same", "tight", "crowd",
    "original", "overview", "loupe", "focus", "amount", "height", "lower",
    "originalPairs", "newPairs", "verdict", "story",
  ]) {
    elements[id] = {
      _value: id === "series" ? "rust-2015-all" : id === "width" ? "960" : id === "size" ? "8" : "",
      get value() { return this._value; },
      set value(v) { this._value = String(v); },
      textContent: "",
      innerHTML: "",
      style: {},
      clientWidth: id === "overview" || id === "loupe" ? 700 : 0,
      attributes: {},
      events: {},
      setAttribute(name, value) { this.attributes[name] = String(value); },
      addEventListener(name, handler) { this.events[name] = handler; },
    };
  }
  const seriesData = Object.fromEntries(["rust-2015-all", "rust-2015-minor"].map((name) => [name, {
    positions: [0, 1],
    domain: [0, 1],
    labels: ["1.0.0", "1.1.0"],
    dates: ["1 Jan 2015", "2 Jan 2015"],
  }]));
  const placed = (anchors) => ({
    dx: new Float64Array(anchors.length),
    dy: new Float64Array(anchors.length),
    movement: 0,
    height: 0,
    status: "placed",
  });
  const rails = (anchors) => {
    const status = statuses.shift() || "placed";
    return status === "placed" ? placed(anchors) : { status };
  };
  vm.runInNewContext(source, {
    document: { getElementById: (id) => elements[id] },
    seriesData,
    rails,
    addEventListener() {},
  });
  return elements;
}

function assertCleared(elements) {
  for (const id of ["original", "overview", "loupe"]) {
    assert.equal(elements[id].innerHTML, "");
    assert.equal(elements[id].attributes.viewBox, "0 0 0 0");
    assert.equal(elements[id].style.height, "0px");
  }
  assert.equal(elements.verdict.textContent, "Check the scale.");
  assert.match(elements.story.textContent, /clearance check/);
  assert.equal(elements.amount.textContent, "—");
  assert.equal(elements.newPairs.textContent, "—");
}

function assertRendered(elements) {
  for (const id of ["original", "overview", "loupe"]) {
    assert.match(elements[id].innerHTML, /<circle /);
    assert.ok(Number.parseFloat(elements[id].style.height) > 0);
    assert.doesNotMatch(elements[id].innerHTML, /NaN|Infinity|undefined/);
  }
}

test("unresolved initial and later layouts clear drawings, then recover", () => {
  const elements = chartWith(["unresolved", "placed", "unresolved", "placed"]);

  assertCleared(elements);
  elements.width.events.input();
  assertRendered(elements);

  elements.size.events.input();
  assertCleared(elements);
  elements.series.events.input();
  assertRendered(elements);

  for (const [id, series, width, size] of [
    ["same", "rust-2015-all", "960", "8"],
    ["tight", "rust-2015-minor", "640", "8"],
    ["crowd", "rust-2015-all", "320", "13"],
  ]) {
    elements[id].events.click();
    assertRendered(elements);
    assert.equal(elements.series.value, series);
    assert.equal(elements.width.value, width);
    assert.equal(elements.size.value, size);
    assert.equal(elements[id].attributes["aria-pressed"], "true");
  }
});
