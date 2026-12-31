(() => {
  const el = (id) => document.getElementById(id);
  const fmt = (x) => x.toFixed(2).replace(/\.00$/, "");
  const px = (x) => fmt(x) + " px";
  const dot = (x, y, r, attrs) =>
    '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" ' + attrs + "/>";
  const line = (x, y, u, v, attrs) =>
    '<line x1="' + x + '" y1="' + y + '" x2="' + u + '" y2="' + v + '" ' + attrs + "/>";
  const tx = (x, y, s, color = "#17353b") =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" fill="' +
    color +
    '" text-anchor="middle" font-size="13" font-weight="600">' +
    s +
    "</text>";
  const rust = "#a54022",
    green = "#00634f";
  const ids = ["series", "width", "size"];
  const presets = {
    same: ["rust-2015-all", 960, 8],
    tight: ["rust-2015-minor", 640, 8],
    crowd: ["rust-2015-all", 320, 13],
  };
  const write = (id, t) => {
    el(id).textContent = t;
  };
  const tolerance = 1e-8;
  function clearLayout() {
    for (const id of ["original", "overview", "loupe"]) {
      const svg = el(id);
      svg.innerHTML = "";
      svg.setAttribute("viewBox", "0 0 0 0");
      svg.style.height = "0px";
    }
    write("focus", "Layout unresolved");
    write("amount", "—");
    write("height", "—");
    write("lower", "—");
    write("originalPairs", "—");
    write("newPairs", "—");
    write("verdict", "Check the scale.");
    write("story", "The numerical layout failed its clearance check. Try a different width.");
  }
  function paint() {
    const name = el("series").value,
      data = seriesData[name];
    const w = Number(el("width").value),
      c = Number(el("size").value),
      r = c / 2;
    write("widthOut", px(w));
    write("sizeOut", px(c));
    for (const [key, p] of Object.entries(presets)) {
      el(key).setAttribute("aria-pressed", JSON.stringify(p) === JSON.stringify([name, w, c]));
    }
    const dates = data.positions.map((d) => (d * w) / data.domain[1]);
    const placed = rails(dates, { diameter: c, tolerance });
    if (placed?.status !== "placed") return clearLayout();
    const { dx, dy, movement, height, horizontal, gap, violation, resolution } = placed;
    if (![movement, height, horizontal, gap, violation, resolution].every(
      (v) => Number.isFinite(v) && v >= 0,
    ) || violation > tolerance || resolution > tolerance || height > r + tolerance)
      return clearLayout();
    for (const offsets of [dx, dy]) {
      if (!(Array.isArray(offsets) || ArrayBuffer.isView(offsets)) ||
          offsets.length !== dates.length || !dates.every((_, i) => Number.isFinite(offsets[i])))
        return clearLayout();
    }
    const x = dates.map((d, i) => d + dx[i]);
    const firstRow = dy[0] < 0 ? -height : height;
    let cost = 0;
    for (let i = 0; i < dates.length; i++) {
      if (Math.abs(dy[i] - (i % 2 ? -firstRow : firstRow)) > tolerance) return clearLayout();
      cost = Math.max(cost, Math.hypot(dx[i], dy[i]));
    }
    if (Math.abs(cost - movement) > tolerance) return clearLayout();
    const minX = Math.min(0, ...x) - r - 2,
      maxX = Math.max(w, ...x) + r + 2;
    const base = el("overview").clientWidth || 700;
    const scale = base / (maxX - minX);
    const projectX = (v) => (v - minX) * scale;
    const size = r * scale;
    let focused = name.endsWith("all") && movement <= c ? data.labels.indexOf("1.22.0") : -1;
    if (focused < 0)
      focused = Math.max(
        0,
        Math.min(
          x.length - 2,
          dx.reduce((id, m, i) => (Math.abs(m) > Math.abs(dx[id]) ? i : id), 0),
        ),
      );
    // A two-mark close-up uses its own scale to preserve the date-to-dot vectors.
    const f = focused,
      j = f + 1;
    const low = Math.min(x[f], dates[f], x[j], dates[j]) - r;
    const high = Math.max(x[f], dates[f], x[j], dates[j]) + r;
    const box = el("loupe"),
      W = 400,
      H = 174,
      mid = (low + high) / 2;
    const zoom = Math.min(290 / (high - low), 57 / (height + r));
    const xs = (v) => W / 2 + (v - mid) * zoom;
    const baseline = Math.ceil(Math.max(19, scale * (r + height) + 10));

    // Check the actual center coordinates before drawing. Compare all
    // distances in timeline pixels, including after each SVG projection.
    function safeCenters(indices, project, y, factor) {
      if (!(Number.isFinite(factor) && factor > 0)) return false;
      const centers = [];
      for (const i of indices) {
        const a = project(dates[i]), b = project(x[i]), v = y + dy[i] * factor;
        if (![a, b, v].every(Number.isFinite)) return false;
        const moveX = (b - a) / factor, moveY = (v - y) / factor;
        if (Math.abs(moveX - dx[i]) > tolerance || Math.abs(moveY - dy[i]) > tolerance ||
            Math.hypot(moveX, moveY) > movement + tolerance) return false;
        for (const [u, t] of centers) {
          if ((b - u) / factor < -tolerance || Math.hypot(b - u, v - t) / factor < c - tolerance)
            return false;
        }
        centers.push([b, v]);
      }
      return true;
    }
    if (!safeCenters(x.keys(), (v) => v, 0, 1) ||
        !safeCenters(x.keys(), projectX, baseline, scale) ||
        !safeCenters([f, j], xs, H / 2, zoom)) return clearLayout();

    let overlaps = 0,
      minGap = Infinity;
    for (let i = 0; i < dates.length; i++)
      for (let j = 0; j < i; j++) {
        const gap = dates[i] - dates[j];
        minGap = Math.min(gap, minGap);
        if (gap < c - 1e-7) overlaps++;
      }
    for (const after of [false, true]) {
      const svg = el(after ? "overview" : "original");
      const y = after ? baseline : Math.ceil(Math.max(19, scale * r + 10));
      svg.setAttribute("viewBox", "0 0 " + base + " " + y * 2);
      svg.style.height = y * 2 + "px";
      let s = line(projectX(0), y, projectX(w), y, 'stroke="#9aafa9" stroke-width="1"');
      if (after)
        for (let i = 0; i < x.length; i++)
          s += line(
            projectX(dates[i]),
            y,
            projectX(x[i]),
            y + dy[i] * scale,
            'stroke="#71918d" stroke-width=".75" opacity=".77"',
          );
      for (let i = 0; i < x.length; i++) {
        const ax = projectX(dates[i]),
          bx = projectX(x[i]),
          by = y + dy[i] * scale;
        const flagged = i === focused || i === focused + 1;
        if (after) {
          s += dot(
            bx,
            by,
            size,
            'fill="' +
              (flagged ? rust : green) +
              '" stroke="#fffefa" stroke-width="' +
              Math.min(0.7, size * 0.17) +
              '"',
          );
        } else {
          s += dot(
            ax,
            y,
            size,
            'fill="' +
              rust +
              '" fill-opacity="' +
              (flagged ? ".9" : ".28") +
              '" stroke="' +
              rust +
              '" stroke-width="0.7"',
          );
        }
      }
      svg.innerHTML = s;
    }
    box.setAttribute("viewBox", "0 0 " + W + " " + H);
    box.style.height = Math.min(205, Math.max(125, (box.clientWidth * H) / W)) + "px";
    let detail = line(16, H / 2, W - 16, H / 2, 'stroke="#92aaa2" stroke-width="1"');
    for (const i of [f, j]) {
      const a = xs(dates[i]),
        b = xs(x[i]),
        by = H / 2 + dy[i] * zoom;
      detail += dot(b, by, r * zoom, 'fill="#cce9dc" stroke="' + green + '" stroke-width="1.5"');
      detail += line(a, H / 2, b, by, 'stroke="#335855" stroke-width="1.7"');
      detail += dot(b, by, 2.6, 'fill="' + green + '"');
      const ly = dy[i] < 0 || (dy[i] === 0 && i === f) ? 18 : H - 9;
      const lx = i === f ? 54 : W - 54;
      detail += line(lx, ly + (ly === 18 ? 5 : -13), b, by, 'stroke="#4a6966" stroke-width=".85"');
      detail += tx(lx, ly, "v" + data.labels[i]);
    }
    for (const i of new Set([dates[f], dates[j]])) {
      detail += dot(
        xs(i),
        H / 2,
        r * zoom,
        'fill="none" stroke="' + rust + '" stroke-width="1.3" stroke-dasharray="4 3"',
      );
      detail += dot(xs(i), H / 2, 3.2, 'fill="' + rust + '"');
    }
    box.innerHTML = detail;
    write("focus", dates[f] === dates[j] ? "22 November 2017" : data.dates[f] + " – " + data.dates[j]);
    write("amount", px(movement));
    const pairs = Math.max(0, (c - minGap) / 2);
    write("height", px(height));
    write("lower", "≥ " + px(Math.floor(pairs * 100) / 100));
    write("originalPairs", overlaps + " overlapping " + (overlaps === 1 ? "pair" : "pairs"));
    write("newPairs", "0 overlapping pairs");
    let title = "The closest pair tells only part of the story.",
      story =
        "Each dot can have a neighbor on either side. Moving it away from one can bring it closer to the other.";
    if (!overlaps) {
      title = "Every date fits as it is.";
      story = "Try a shorter timeline or larger marks to make the dates compete for space.";
    } else if (movement > c) {
      title = "This timeline needs more room.";
      const count = Math.ceil(x.length / 2);
      const span = (count - 1) * c;
      story = span > w
        ? "One row holds at least " + count + " dots. Their centers span at least " +
          px(span) + " on a " + px(w) + " timeline. A dot must shift horizontally by at least " +
          px((span - w) / 2) + ". Try splitting the timeline."
        : "The farthest dot moves more than its diameter. Zoom in or split the series into shorter periods.";
    } else if (Math.abs(movement - pairs) < 1e-7) {
      title = "The drawing reaches the pair bound.";
      story = name.endsWith("all")
        ? "Two dots share one date. To get their centers " +
          px(c) +
          " apart, one must move at least " +
          px(r) +
          ". This drawing reaches that limit."
        : "The farthest move equals half the largest overlap, a lower bound even if dots can go anywhere.";
    } else if (name.endsWith("all")) {
      story =
        "The shared date alone forces a " +
        px(r) +
        " move. The other dates require even more room on two symmetric rows.";
    }
    write("verdict", title);
    write("story", story);
  }
  for (const id of ids) el(id).addEventListener("input", paint);
  for (const [key, preset] of Object.entries(presets))
    el(key).addEventListener("click", () => {
      ids.forEach((id, i) => (el(id).value = preset[i]));
      paint();
    });
  addEventListener("resize", paint);
  paint();
})();
