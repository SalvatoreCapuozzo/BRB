// The errors of one model of the leaderboard: one net for each level of reasoning. The list names every model once.
export default function ({ parentElement, data }) {
  const root = parentElement.querySelector(".brb"), tip = tooltip(root);
  root.replaceChildren(tip.box);
  root.dataset.shade = shade(root);
  const models = new Map(); // two models that differ only in the reasoning stand together
  for (const w of data.webs) {
    const name = w.name.replace(/ (Reasoning|Thinking)$/, "");
    models.set(name, [...(models.get(name) || []), w]);
  }
  const webs = h("div", { class: "webs" }), ways = (ww) => ww.map((w) => WAYS[w.reasoning] || w.reasoning).join(", ");
  const show = (name) => { window.__brb_web = name; webs.replaceChildren(...models.get(name).map((w) => h("figure", {}, radar(w, data.errors, tip)))); };
  const first = models.has(window.__brb_web) ? window.__brb_web : [...models.keys()][0];
  root.prepend(h("label", { class: "of" }, "Model", h("select", { "data-name": "web", onchange: (e) => show(e.target.value) }, [...models].map(([name, ww]) => h("option", { value: name, selected: name === first }, `${name} (${ways(ww)})`)))), webs);
  if (first) show(first);
}
