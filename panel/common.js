// Small helpers for the panels of this page. No library, and nothing is loaded from elsewhere.

const SVG = "http://www.w3.org/2000/svg";

// h("p", {class: "x", onclick: f}, "text", child, ...)   text is always set as text, never as HTML
function h(tag, props = {}, ...children) {
  const el = ["svg", "g", "polygon", "line", "circle", "text", "tspan"].includes(tag) ? document.createElementNS(SVG, tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat(9)) if (c !== null && c !== undefined && c !== false) el.append(c);
  return el;
}

const percent = (x) => (x === null || x === undefined ? "-" : `${Math.round(100 * x)}%`);
const gb = (bytes) => `${(bytes / 1e9).toFixed(bytes < 9.95e9 ? 1 : 0)} GB`;

const exact = (x) => (x === null || x === undefined ? "-" : `${(100 * x).toFixed(2)}%`); // the BRB score and the overall error

// 3 minutes 20 seconds, 47 minutes, 1 hour 47 minutes, 1 day 3 hours 10 minutes
function duration(seconds) {
  const s = Math.max(0, Math.round(seconds)), m = Math.round(s / 60);
  const words = (...units) => units.filter(([n]) => n).map(([n, word]) => `${n} ${word}${n === 1 ? "" : "s"}`).join(" ");
  if (s < 600) return words([Math.floor(s / 60), "minute"], [s % 60, "second"]) || "0 seconds";
  return words([Math.floor(m / 1440), "day"], [Math.floor(m / 60) % 24, "hour"], [m % 60, "minute"]);
}

// "03:12", or "Saturday, 03:12" on another day
function clock(time) {
  const day = new Date(time), hour = { hour: "2-digit", minute: "2-digit" };
  return day.toDateString() === new Date().toDateString() ? day.toLocaleTimeString("en-GB", hour) : day.toLocaleString("en-GB", { weekday: "long", ...hour });
}

// The colours of the charts follow the theme of the page, which can be another one than that of the system.
function shade(root) {
  const probe = h("span", { style: "color: var(--st-background-color, #fff); display: none" });
  root.append(probe);
  const [r, g, b] = (getComputedStyle(probe).color.match(/[\d.]+/g) || [255, 255, 255]).map(Number);
  probe.remove();
  return 0.299 * r + 0.587 * g + 0.114 * b < 128 ? "dark" : "light";
}

const WAYS = { none: "no reasoning", low: "low reasoning", medium: "medium reasoning", high: "high reasoning" };

// One model as a net: every axis is one kind of error, from 0% in the middle to 100% of the tasks.
// web: {name, reasoning, overall, errors: {kind: share}}, errors: {kind: [name, meaning]}
function radar(web, errors, tip) {
  const [wide, high, mx, my, reach] = [430, 372, 215, 214, 104];
  const shares = Object.keys(errors).filter((k) => web.errors[k] !== null && web.errors[k] !== undefined).map((k) => [k, 100 * web.errors[k]]);
  const at = (n, r) => [mx + r * Math.sin((2 * Math.PI * n) / shares.length), my - r * Math.cos((2 * Math.PI * n) / shares.length)];
  const line = (r) => shares.map((_, n) => at(n, r).map((x) => x.toFixed(1)).join(",")).join(" ");
  const way = WAYS[web.reasoning] || `${web.reasoning} reasoning`;
  const colour = `var(--plot-${web.reasoning === "none" ? "none" : web.reasoning === "low" || web.reasoning === "medium" ? "low" : "high"})`;
  const label = `${web.name}, ${way}: overall error ${web.overall}; ` + shares.map(([k, x]) => `${errors[k][0]} ${Math.round(x)}%`).join(", ");
  const svg = h("svg", { viewBox: `0 0 ${wide} ${high}`, role: "img", "aria-label": label, class: "radar" });
  svg.append(
    h("text", { x: mx, y: 26, "text-anchor": "middle", class: "name" }, web.name),
    h("text", { x: mx, y: 48, "text-anchor": "middle", class: "lost" }, "Overall error ", h("tspan", {}, web.overall)),
    h("circle", { cx: mx - 3.1 * way.length - 9, cy: 62, r: 4, fill: colour }),
    h("text", { x: mx + 3, y: 66, "text-anchor": "middle", class: "quiet" }, way),
  );
  for (const ring of [25, 50, 75, 100]) svg.append(h("polygon", { points: line((reach * ring) / 100), class: "grid" }));
  shares.forEach((_, n) => { const [x, y] = at(n, reach); svg.append(h("line", { x1: mx, y1: my, x2: x, y2: y, class: "grid" })); });
  const dots = shares.map(([, x], n) => at(n, (reach * x) / 100));
  svg.append(h("polygon", { points: dots.map((p) => p.map((x) => x.toFixed(1)).join(",")).join(" "), fill: colour, "fill-opacity": 0.22, stroke: colour, "stroke-width": 2, "stroke-linejoin": "round" }));
  for (const ring of [50, 100]) svg.append(h("text", { x: mx - 4, y: my - (reach * ring) / 100 + 11, "text-anchor": "end", class: "tick" }, `${ring}%`));
  shares.forEach(([k, x], n) => {
    const [dx, dy] = dots[n], [tx, ty] = at(n, reach + 11), side = Math.abs(tx - mx) < 5 ? "middle" : tx > mx ? "start" : "end";
    const words = side === "middle" ? [errors[k][0]] : errors[k][0].split(" ").reduce((a, w, i) => (i < 2 ? [...a, w] : [a[0], `${a[1]} ${w}`]), []);
    const top = side === "middle" ? (ty < my ? ty - 14 : ty + 11) : ty + 4 - 7 * words.length;
    const about = (e) => tip.show(meaning(errors, k), e);
    svg.append(h("text", { "text-anchor": side, class: "why", onpointerenter: about, onpointerleave: () => tip.hide() }, ...words.map((w, i) => h("tspan", { x: tx, y: top + 13 * i, class: "quiet" }, w)), h("tspan", { x: tx, y: top + 13 * words.length, class: "share" }, `${Math.round(x)}%`)));
    const says = `${errors[k][0]}: ${Math.round(x)}% of the tasks. The model ${errors[k][1]}.`;
    const show = (e) => tip.show(says, e), hide = () => tip.hide();
    svg.append(h("g", { tabindex: 0, "aria-label": says, onpointerenter: show, onpointermove: show, onpointerleave: hide, onfocus: show, onblur: hide }, h("circle", { cx: dx, cy: dy, r: 12, fill: "transparent" }), h("circle", { cx: dx, cy: dy, r: 3.5, fill: colour })));
  });
  return svg;
}

// Shows a text while the pointer or the keyboard is on ``el``, for example what an error means.
function explain(el, text, tip) {
  const show = (e) => tip.show(text, e), hide = () => tip.hide();
  el.setAttribute("tabindex", 0);
  el.classList.add("why");
  for (const [on, does] of [["pointerenter", show], ["pointerleave", hide], ["focus", show], ["blur", hide]]) el.addEventListener(on, does);
  return el;
}
const meaning = (errors, k) => `${errors[k][0]}: the model ${errors[k][1]}.`;

// A line of text beside the pointer.
function tooltip(root) {
  const box = h("div", { class: "tip", role: "status", hidden: true });
  root.append(box);
  return {
    box,
    show(text, event) {
      box.textContent = text;
      box.hidden = false;
      const r = event.currentTarget.getBoundingClientRect(), wide = box.offsetWidth;
      box.style.left = `${Math.max(8, Math.min(innerWidth - wide - 8, r.left + r.width / 2 - wide / 2))}px`;
      box.style.top = `${r.top - box.offsetHeight - 8 > 0 ? r.top - box.offsetHeight - 8 : r.bottom + 8}px`;
    },
    hide() { box.hidden = true; },
  };
}
