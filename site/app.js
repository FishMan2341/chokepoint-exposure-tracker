"use strict";
(async () => {
const $ = (s) => document.querySelector(s);
const NS = "http://www.w3.org/2000/svg";
const svg = (tag, at = {}, text) => {
  const e = document.createElementNS(NS, tag);
  for (const k in at) e.setAttribute(k, at[k]);
  if (text != null) e.textContent = text;
  return e;
};
const el = (tag, cls, ...kids) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  e.append(...kids);
  return e;
};
const link = (href, text) => { const a = el("a", "", text); a.href = href; return a; };
const DAY = 864e5;
const parse = (s) => Date.parse(s + "T00:00:00Z");
const fmt = (t, o) => new Intl.DateTimeFormat("en-GB", { timeZone: "UTC", ...o }).format(t);
const sgn = (x) => (x > 0 ? "+" : x < 0 ? "\u2212" : "");
const pct = (x) => sgn(x) + (Math.abs(x) * 100).toFixed(1) + "%";
const score = (x) => sgn(x) + Math.abs(x);
const corr = (x) => (x < 0 ? "\u2212" : "") + Math.abs(x).toFixed(3);
const calm = matchMedia("(prefers-reduced-motion: reduce)");

let D;
try {
  const r = await fetch("data.json");
  if (!r.ok) throw new Error(r.status);
  D = await r.json();
} catch (e) {
  $("#ship-d").textContent = "The chart data did not load. Reload the page to try again.";
  return;
}

/* Redraw a chart when its width changes */
const responsive = (box, draw) => {
  let last = 0;
  new ResizeObserver(() => {
    const w = Math.floor(box.clientWidth);
    if (w && w !== last) { last = w; draw(w); }
  }).observe(box);
};
const table = (box, heads, rows) => {
  const t = el("table"), h = el("tr"), b = el("tbody");
  heads.forEach((x) => { const c = el("th", "", x); c.scope = "col"; h.append(c); });
  rows.forEach((r) => {
    const tr = el("tr");
    r.forEach((x, i) => { const c = el(i ? "td" : "th", "", String(x)); if (!i) c.scope = "row"; tr.append(c); });
    b.append(tr);
  });
  t.append(el("thead", "", h), b);
  box.append(t);
};

/* ---------- Map ---------- */
const K = 178.987, LON0 = 49.5, LAT0 = 30.6;
const xy = ([lon, lat]) => [(lon - LON0) * K, (LAT0 - lat) * 200];
// The two lanes bend round the Musandam peninsula. Positions are illustrative.
const LANES = [
  [[49.9, 27.9], [51.4, 26.95], [53.0, 26.12], [54.3, 26.02], [55.15, 26.12], [55.75, 26.36], [56.2, 26.62], [56.5, 26.66], [56.78, 26.45], [56.98, 26.0], [57.25, 25.55], [58.2, 25.1], [59.6, 24.8]],
  [[49.8, 27.6], [51.3, 26.65], [53.0, 25.82], [54.3, 25.72], [55.25, 25.93], [55.85, 26.2], [56.22, 26.47], [56.45, 26.5], [56.62, 26.35], [56.75, 25.95], [56.95, 25.45], [58.0, 24.95], [59.6, 24.62]],
].map((l) => l.map(xy));
const smooth = (p) => {
  let d = `M${p[0]}`;
  for (let i = 0; i < p.length - 1; i++) {
    const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], e = p[i + 2] || c;
    d += `C${b[0] + (c[0] - a[0]) / 6} ${b[1] + (c[1] - a[1]) / 6} ${c[0] - (e[0] - b[0]) / 6} ${c[1] - (e[1] - b[1]) / 6} ${c}`;
  }
  return d;
};
const map = $(".map"), hero = $(".hero"), shipBox = $("#ships");
const defs = svg("defs");
defs.append(svg("path", { id: "hull", d: "M-6-1.9H3.2L6.4 0 3.2 1.9H-6Z" }));
map.prepend(defs);
const lanes = LANES.map((l) => { const p = svg("path", { class: "lane", d: smooth(l) }); $("#lanes").append(p); return p; });
const H = D.hormuz, MAX = Math.max(...H.n), T0 = parse(H.start);
const ships = Array.from({ length: MAX }, () => { const u = svg("use", { href: "#hull", class: "off" }); shipBox.append(u); return u; });
let tracks = [], phase = 0, zoom = 1;
const measure = () => {
  // Only use the stretch of each lane that is on screen, so every counted ship can be seen.
  const m = map.getBoundingClientRect(), h = hero.getBoundingClientRect();
  zoom = m.width / 2774.3;
  const x0 = (h.left - m.left + 10) / zoom, x1 = (h.right - m.left - 10) / zoom, y1 = (h.bottom - m.top - 34) / zoom;
  tracks = lanes.map((p) => {
    const len = p.getTotalLength(), pts = [];
    for (let s = 0; s <= len; s += 6) {
      const q = p.getPointAtLength(s);
      if (q.x > x0 && q.x < x1 && q.y < y1) pts.push([q.x, q.y]);
    }
    return pts;
  });
};
const placeShips = () => {
  const size = Math.max(0.82, Math.min(1.25, zoom * 1.09)) / zoom;
  ships.forEach((u, i) => {
    const lane = i % 2, pts = tracks[lane], j = i >> 1;
    if (!pts || pts.length < 3) return;
    let f = (j * 0.61803 + 0.21 + phase) % 1;
    const at = (lane ? f : 1 - f) * (pts.length - 2), k = Math.floor(at), r = at - k, a = pts[k], b = pts[k + 1];
    let ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const off = (((j * 0.7548 + 0.13) % 1) - 0.5) * 30;
    const x = a[0] + (b[0] - a[0]) * r - Math.sin(ang) * off, y = a[1] + (b[1] - a[1]) * r + Math.cos(ang) * off;
    if (!lane) ang += Math.PI;
    u.setAttribute("transform", `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(ang * 57.2958).toFixed(1)}) scale(${size.toFixed(3)})`);
  });
};
new ResizeObserver(() => { measure(); placeShips(); }).observe(hero);

/* ---------- Ship log ---------- */
const dayIn = $("#day"), idx = (s) => Math.round((parse(s) - T0) / DAY);
dayIn.max = H.n.length - 1;
let day = idx("2026-02-20"), moveCursor = () => {};
const showDay = (i) => {
  day = i;
  const n = H.n[i], t = T0 + i * DAY, words = fmt(t, { weekday: "short", day: "numeric", month: "long", year: "numeric" });
  $("#ship-n").textContent = n;
  $("#ship-w").textContent = n === 1 ? "ship" : "ships";
  $("#ship-d").textContent = words;
  dayIn.value = i;
  dayIn.setAttribute("aria-valuetext", `${words}: ${n} ${n === 1 ? "ship" : "ships"}`);
  ships.forEach((u, k) => u.classList.toggle("off", k >= n));
  moveCursor();
};
responsive($("#transit"), (w) => {
  const h = 150, L = 30, top = 20, base = h - 24, x = (i) => L + (i / (H.n.length - 1)) * (w - L - 9), y = (v) => base - (v / 130) * (base - top);
  const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, height: h, role: "img", "aria-label": "Ships a day through the Strait of Hormuz in 2026. Counts run between about 40 and 130 until the end of February, fall to almost none in the first days of March, and stay far below the expected level to December." });
  [0, 50, 100].forEach((v) => s.append(svg("line", { class: v ? "axis" : "zero", x1: L, x2: w, y1: y(v), y2: y(v) }), svg("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end" }, v)));
  const pts = H.n.map((v, i) => `${x(i).toFixed(1)} ${y(v).toFixed(1)}`);
  s.append(svg("path", { class: "area", d: `M${x(0)} ${base}L${pts.join("L")}L${x(H.n.length - 1)} ${base}Z` }));
  s.append(svg("path", { class: "ref", d: "M" + H.exp.map((v, i) => `${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join("L") }));
  s.append(svg("path", { class: "line", d: "M" + pts.join("L") }));
  const end = H.n.length - 1;
  s.append(svg("text", { class: "halo", x: w - 9, y: Math.min(...H.exp.slice(-120).map(y)) - 8, "text-anchor": "end" }, "Expected from earlier years"));
  s.append(svg("text", { class: "strong", x: x(end), y: y(28), "text-anchor": "end" }, "Ships counted a day"));
  const step = w < 520 ? 3 : 1;
  for (let m = 0; m < 12; m += step) s.append(svg("text", { x: x((Date.UTC(2026, m, 1) - T0) / DAY), y: h - 6 }, fmt(Date.UTC(2026, m, 1), { month: "short" })));
  const c = svg("line", { class: "cursor", y1: top - 14, y2: base });
  s.append(c);
  moveCursor = () => { c.setAttribute("x1", x(day)); c.setAttribute("x2", x(day)); };
  moveCursor();
  const go = (e) => {
    if (e.pointerType !== "mouse" && e.type === "pointermove" && !e.buttons) return;
    stop();
    showDay(Math.max(0, Math.min(end, Math.round(((e.offsetX - L) / (w - L - 9)) * end))));
  };
  const hit = svg("rect", { x: 0, y: 0, width: w, height: h, fill: "transparent" });
  hit.addEventListener("pointerdown", go);
  hit.addEventListener("pointermove", (e) => { if (e.buttons) go(e); });
  s.append(hit);
  $("#transit").replaceChildren(s);
  // Line the slider up with the plot: the thumb is 18px wide.
  dayIn.style.marginLeft = L - 9 + "px";
  dayIn.style.width = w - L + 9 + "px";
});
table($("#t-month"), ["Month", "Ships a day"], D.monthly.map(([m, v]) => [m + (m.startsWith("December") ? " (to the 20th)" : ""), v.toFixed(1)]));

const FROM = idx("2026-02-20"), REST = idx("2026-03-05"), playBtn = $("#play");
let raf = 0;
const stop = () => { cancelAnimationFrame(raf); raf = 0; playBtn.textContent = "Replay"; };
const play = () => {
  stop();
  if (calm.matches) { showDay(day === REST ? FROM : REST); return; }
  playBtn.textContent = "Stop";
  let start = 0, prev = 0;
  showDay(FROM);
  const tick = (t) => {
    start ||= t; prev ||= t;
    phase = (phase + (t - prev) * 0.000022) % 1;
    prev = t;
    placeShips();
    const d = Math.min(REST, FROM + Math.floor((t - start) / 370));
    if (d !== day) showDay(d);
    if (t - start > (REST - FROM) * 370 + 500) stop(); else raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);
};
playBtn.addEventListener("click", () => (raf ? stop() : play()));
dayIn.addEventListener("input", () => { stop(); showDay(+dayIn.value); });
showDay(calm.matches ? REST : FROM);
if (!calm.matches) {
  const io = new IntersectionObserver((e) => {
    if (e.some((x) => x.isIntersecting)) { io.disconnect(); if (day === FROM) play(); }
  }, { rootMargin: "0px 0px -40px 0px" });
  io.observe($(".neatline"));
}

/* ---------- Ordinary weeks ---------- */
const W = D.weeks, EV = D.event;
let week = -1, ringWeek = () => {};
const weekIn = $("#week-i");
weekIn.max = W.length - 1;
const span = (a, b) => {
  const p = parse(a), q = parse(b), same = a.slice(0, 7) === b.slice(0, 7), yr = a.slice(0, 4) === b.slice(0, 4);
  return `${fmt(p, { day: "numeric", ...(same ? {} : { month: "long" }), ...(yr ? {} : { year: "numeric" }) })} to ${fmt(q, { day: "numeric", month: "long", year: "numeric" })}`;
};
const showWeek = (i) => {
  week = i;
  const [a, b, r, strong] = W[i], june = a.startsWith("2025-06");
  const out = $("#week-out");
  out.replaceChildren(el("strong", "", `${span(a, b)}: ${corr(r)}. `),
    strong ? `At least as strong as the closure week${r < 0 ? ", in the opposite direction" : ""}, with Hormuz open.` : "Weaker than the closure week.",
    strong && june ? " This one was around the war between Israel and Iran." : "");
  weekIn.value = i;
  weekIn.setAttribute("aria-valuetext", out.textContent);
  ringWeek();
};
responsive($("#weeks"), (w) => {
  const lim = 0.75, bin = 0.05, bins = Math.round((2 * lim) / bin), cell = Math.min(32, w / bins), r = Math.min(9.5, cell * 0.43), pitch = 2 * r + 1.5;
  const stacks = Array.from({ length: bins }, () => []);
  W.forEach((k, i) => stacks[Math.min(bins - 1, Math.floor((k[2] + lim) / bin + 1e-9))].push(i));
  // Strong weeks sit at the foot of a shared column so they read as a group.
  stacks.forEach((s) => s.sort((a, b) => W[b][3] - W[a][3] || a - b));
  const plotW = cell * bins, left = (w - plotW) / 2, tall = Math.max(...stacks.map((s) => s.length)) * pitch, top = 62, base = top + tall, h = base + 48;
  const x = (v) => left + ((v + lim) / (2 * lim)) * plotW;
  const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, height: h, role: "img", "aria-label": `Dot plot of the correlation in ${W.length} ordinary weeks. Most sit between minus 0.5 and 0.5. ${W.filter((k) => k[3]).length} are at least as far from zero as the closure week, at ${EV}.` });
  s.append(svg("line", { class: "zero", x1: left, x2: left + plotW, y1: base + 2, y2: base + 2 }));
  [-0.5, 0, 0.5].forEach((v) => s.append(svg("text", { x: x(v), y: base + 20, "text-anchor": "middle" }, v ? corr(v).slice(0, -2) : "0")));
  s.append(svg("text", { x: left, y: base + 40 }, "\u2190 Backwards"), svg("text", { x: x(0), y: base + 40, "text-anchor": "middle" }, "No link"), svg("text", { x: left + plotW, y: base + 40, "text-anchor": "end" }, "Better match \u2192"));
  const pos = [];
  stacks.forEach((st, b) => st.forEach((i, j) => {
    const cx = left + (b + 0.5) * cell, cy = base - 2 - r - j * pitch;
    pos[i] = [cx, cy];
    s.append(svg("circle", { class: W[i][3] ? "d-str" : "d-ord", cx, cy, r }));
  }));
  s.append(svg("line", { class: "ev-mirror", x1: x(-EV), x2: x(-EV), y1: top - 14, y2: base + 2 }), svg("line", { class: "ev-line", x1: x(EV), x2: x(EV), y1: top - 20, y2: base + 2 }));
  s.append(svg("path", { class: "d-ev", d: `M${x(EV)} ${top - 30}l8 8-8 8-8-8z` }));
  s.append(svg("text", { class: "strong", x: Math.min(w, x(EV) + 62), y: 14, "text-anchor": "end" }, `Closure week, ${EV}`));
  s.append(svg("text", { x: x(-EV), y: top - 20, "text-anchor": w < 520 ? "start" : "middle", ...(w < 520 ? { dx: -30 } : {}) }, "As strong, reversed"));
  const ring = svg("circle", { class: "pickring", r: r + 3, visibility: "hidden" });
  s.append(ring);
  ringWeek = () => { if (week >= 0) { ring.setAttribute("visibility", "visible"); ring.setAttribute("cx", pos[week][0]); ring.setAttribute("cy", pos[week][1]); } };
  ringWeek();
  const near = (e) => {
    let best = -1, bd = 26 * 26;
    pos.forEach(([a, b], i) => { const d = (a - e.offsetX) ** 2 + (b - e.offsetY) ** 2; if (d < bd) { bd = d; best = i; } });
    if (best >= 0 && best !== week) showWeek(best);
  };
  s.addEventListener("click", near);
  s.addEventListener("pointermove", (e) => e.pointerType === "mouse" && near(e));
  $("#weeks").replaceChildren(s);
});
weekIn.addEventListener("input", () => showWeek(+weekIn.value));

/* ---------- Companies ---------- */
const C = D.companies, by = Object.fromEntries(C.map((c) => [c.t, c]));
let cur = null, ringCo = () => {};
const kind = (c) => (!c.score ? "s-zero" : c.score > 0 === c.car > 0 ? "s-hit" : "s-miss");
responsive($("#strip"), (w) => {
  const L = 34, r = w < 520 ? 5.5 : 7, lo = -0.13, hi = 0.34, x = (v) => L + ((v - lo) / (hi - lo)) * (w - L - 6), top = 24;
  const s = svg("svg", { role: "img", "aria-label": "Company returns by score. Companies scored above zero mostly rose and those scored below zero mostly fell, with clear exceptions. Those scored 0 are spread from about minus 10 to plus 21 percent. Every value is in the table below." });
  const marks = [], pos = {};
  let y = top;
  for (let v = 3; v >= -3; v--) {
    const row = C.filter((c) => c.score === v).sort((a, b) => a.car - b.car), put = [];
    row.forEach((c) => {
      const cx = x(c.car);
      let k = 0, dy = 0;
      for (; ; k++) {
        dy = (k % 2 ? -1 : 1) * Math.ceil(k / 2) * 3;
        if (put.every(([a, b]) => (a - cx) ** 2 + (b - dy) ** 2 >= (2 * r + 1.5) ** 2)) break;
      }
      put.push([cx, dy, c]);
    });
    const ext = Math.max(9, ...put.map((p) => Math.abs(p[1]))) + r + 5, mid = y + ext;
    if (v % 2) s.append(svg("rect", { class: "band", x: 0, y, width: w, height: 2 * ext }));
    marks.push(svg("text", { class: "strong", x: 6, y: mid + 5 }, score(v)));
    put.forEach(([a, b, c]) => { pos[c.t] = [a, mid + b]; marks.push(svg("circle", { class: kind(c), cx: a, cy: mid + b, r: kind(c) === "s-miss" ? r - 1.25 : r })); });
    y += 2 * ext;
  }
  [-0.1, 0, 0.1, 0.2, 0.3].forEach((v) => s.append(svg("line", { class: v ? "axis" : "zero", x1: x(v), x2: x(v), y1: top, y2: y }), svg("text", { x: x(v), y: y + 18, "text-anchor": "middle" }, v ? sgn(v) + Math.abs(v * 100).toFixed(0) + "%" : "0")));
  s.append(svg("text", { x: 0, y: 14 }, "Score"), svg("text", { x: x(0) + 6, y: 14 }, "Abnormal return, 2 to 6 March"));
  s.append(...marks);
  const h = y + 26;
  s.setAttribute("viewBox", `0 0 ${w} ${h}`); s.setAttribute("height", h);
  const ring = svg("circle", { class: "pickring", r: r + 3.5 }), lab = svg("text", { class: "strong halo" });
  s.append(ring, lab);
  ringCo = () => {
    if (!cur) return;
    const [a, b] = pos[cur.t], right = a < w * 0.62;
    ring.setAttribute("cx", a); ring.setAttribute("cy", b);
    lab.textContent = `${cur.name} ${pct(cur.car)}`;
    lab.setAttribute("x", a + (right ? 1 : -1) * (r + 8)); lab.setAttribute("y", b + 5); lab.setAttribute("text-anchor", right ? "start" : "end");
  };
  ringCo();
  s.style.cursor = "pointer";
  s.addEventListener("click", (e) => {
    let best = null, bd = 30 * 30;
    for (const t in pos) { const d = (pos[t][0] - e.offsetX) ** 2 + (pos[t][1] - e.offsetY) ** 2; if (d < bd) { bd = d; best = t; } }
    if (best) pick(best, true);
  });
  $("#strip").replaceChildren(s);
});

const RULE = {
  helped: "It sells something that gets scarce and discloses nothing in the Gulf, so the rules call it helped.",
  hurt: (c) => c.side === "buys" ? "It buys something that gets scarce, so the rules call it hurt." : "It has a Gulf presence and no price link, so the rules call it hurt.",
  mixed: (c) => c.side === "both" ? "Its prices cut both ways, so the rules call it mixed, and mixed counts as 0." : "It sells something that gets scarce but also has a Gulf presence, so the rules call it mixed, and mixed counts as 0.",
  unclear: "Nothing in the filing earned a point. That means unknown, not safe.",
};
const EXTRA = {
  ELV: ["The fall was not about Hormuz: US regulators had ", link("https://www.statnews.com/2026/03/02/elevance-stock-cms-medicare-advantage-enrollment/", "threatened to suspend enrollment in its Medicare plans"), "."],
};
const pick = (t, push) => {
  const c = by[t];
  if (!c) return;
  cur = c;
  $("#co").value = t;
  document.querySelectorAll(".misses button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.t === t));
  ringCo();
  const box = $("#record"), facts = el("dl", "facts");
  const fact = (k, v) => facts.append(el("div", "", el("dt", "", k), el("dd", "", v)));
  fact("Score, from \u22126 to +6", score(c.score));
  fact("Abnormal return, 2 to 6 March", pct(c.car));
  const said = !c.score ? "The score gave no direction. " : c.score > 0 === c.car > 0 ? "It moved the way the score said. One match is not evidence that the score works. " : "It moved against the score. ";
  const rule = typeof RULE[c.dir] === "string" ? RULE[c.dir] : RULE[c.dir](c);
  const verdict = el("p", "verdict", said + `The plain return, market moves included, was ${pct(c.raw)}. ` + (c.earn ? "It also reported earnings on 2 March. " : "") , ...(EXTRA[t] || []));
  const kids = [el("h3", "", c.name), el("p", "sub", `${c.t}, ${c.group.toLowerCase().replace("lng", "LNG")}`), facts, verdict];
  const q = (title, pts, ev, none) => {
    const head = el("h4", "", title);
    if (pts != null) {
      const dots = el("span", "pts", ...[0, 1].map((k) => el("i", k < pts ? "on" : "")));
      dots.setAttribute("aria-hidden", "true");
      head.append(el("span", "", dots, ` ${pts} of 2`));
    } else head.append(el("span", "", "Not scored"));
    const body = el("div");
    ev.forEach((e) => {
      if (e[3]) body.append(el("p", "side", e[3] === "sells" ? "Gains when the price rises:" : "Pays more when the price rises:"));
      body.append(el("blockquote", "", `\u201C${e[4]}\u201D`));
    });
    if (!ev.length) body.append(el("p", "none", none));
    kids.push(el("div", "q", head, body));
  };
  const ev = (k) => c.ev.filter((e) => e[0] === "Hormuz" && e[1] === k);
  q("Does the filing name the strait or the Gulf waterway?", c.route, ev("route"), "Not in a way that earned points.");
  q("Does it disclose operations in the Gulf region?", c.footprint, ev("footprint"), "None found.");
  q("Do its results depend on a price the strait affects?", c.price, ev("price"), "Nothing found that earned points.");
  ["Suez / Red Sea", "Panama"].forEach((p) => {
    const e = c.ev.filter((k) => k[0] === p);
    if (e.length) q(`Also names ${p === "Panama" ? "the Panama Canal" : "Suez or the Red Sea"}`, null, e);
  });
  const sum = c.mag ? `${c.route} + ${c.footprint} + ${c.price} = ${c.mag} ${c.mag === 1 ? "point" : "points"}. ${rule} Score: ${score(c.score)}.` : rule + " Score: 0.";
  kids.push(el("div", "q", el("h4", "", "How that becomes a score"), el("div", "", el("p", "", sum))));
  kids.push(el("p", "src", `10-K filed ${fmt(parse(c.filed), { day: "numeric", month: "long", year: "numeric" })}. `, link(c.url, "Read it at the SEC"), ", or ", link(c.copy, "the Internet Archive copy the quotes were taken from"), "."));
  box.replaceChildren(...kids);
  if (push) history.replaceState(null, "", "#" + t);
};
$("#co").addEventListener("change", (e) => pick(e.target.value, true));
document.querySelectorAll(".misses button").forEach((b) => b.addEventListener("click", () => {
  pick(b.dataset.t, true);
  $("#record").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth", block: "start" });
}));
const fromHash = () => { const t = location.hash.slice(1); if (by[t]) { pick(t); $("#record").scrollIntoView({ block: "start" }); return true; } };
if (!fromHash()) pick("INSW");
addEventListener("hashchange", fromHash);
table($("#t-co"), ["Company", "Industry", "Score", "Abnormal return", "Plain return"], [...C].sort((a, b) => b.score - a.score || b.car - a.car).map((c) => [`${c.name} (${c.t})`, c.group, score(c.score), pct(c.car), pct(c.raw)]));

/* ---------- Other passages ---------- */
D.others.forEach((o) => {
  const cap = el("figcaption", "", el("b", "", o.name)), box = el("div", "chart");
  const t0 = parse(o.start), t1 = t0 + (o.v.length - 1) * 7 * DAY, last = o.v[o.v.length - 1];
  const month = (d) => fmt(parse(d), { month: "long", year: "numeric" });
  cap.append(el("br"), o.spell ? `${o.spell.level}% of expected, ${month(o.spell.start)} to ${o.spell.end ? month(o.spell.end) : "now"}` : "");
  $("#multiples").append(el("figure", "", cap, box));
  responsive(box, (w) => {
    const h = 150, L = 30, top = 8, base = h - 24, x = (t) => L + ((t - t0) / (t1 - t0)) * (w - L - 30), y = (v) => base - (v / 110) * (base - top);
    const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, height: h, role: "img", "aria-label": `${o.name}: ships a day, 2019 to 2026. Latest seven-day average ${Math.round(last)}.` });
    if (o.spell) { const a = x(parse(o.spell.start)), b = o.spell.end ? x(parse(o.spell.end)) : x(t1); s.append(svg("rect", { class: "spell", x: a, y: top, width: b - a, height: base - top })); }
    [0, 50, 100].forEach((v) => s.append(svg("line", { class: v ? "axis" : "zero", x1: L, x2: w - 30, y1: y(v), y2: y(v) }), svg("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end" }, v)));
    s.append(svg("path", { class: "line", d: "M" + o.v.map((v, i) => `${x(t0 + i * 7 * DAY).toFixed(1)} ${y(v).toFixed(1)}`).join("L") }));
    s.append(svg("text", { class: "strong", x: w - 25, y: y(last) + 5 }, Math.round(last)));
    [2020, 2022, 2024, 2026].forEach((v) => s.append(svg("text", { x: x(Date.UTC(v, 0, 1)), y: h - 6, "text-anchor": "middle" }, v)));
    const c = svg("line", { class: "cursor", y1: top, y2: base, visibility: "hidden" }), tip = svg("text", { class: "strong halo", y: top + 12 });
    s.append(c, tip);
    const at = (e) => {
      const i = Math.max(0, Math.min(o.v.length - 1, Math.round(((e.offsetX - L) / (w - L - 30)) * (o.v.length - 1)))), px = x(t0 + i * 7 * DAY), r = px < w / 2;
      c.setAttribute("x1", px); c.setAttribute("x2", px); c.setAttribute("visibility", "visible");
      tip.textContent = `${Math.round(o.v[i])} a day, ${fmt(t0 + i * 7 * DAY, { day: "numeric", month: "short", year: "numeric" })}`;
      tip.setAttribute("x", px + (r ? 6 : -6)); tip.setAttribute("text-anchor", r ? "start" : "end");
    };
    s.addEventListener("pointermove", at); s.addEventListener("click", at);
    s.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") { c.setAttribute("visibility", "hidden"); tip.textContent = ""; } });
    box.replaceChildren(s);
  });
});
document.documentElement.dataset.ready = "1";
})();
