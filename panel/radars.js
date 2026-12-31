// The errors of every model in the leaderboard, one net for each.
export default function ({ parentElement, data }) {
  const root = parentElement.querySelector(".brb");
  root.replaceChildren();
  root.dataset.shade = shade(root);
  const tip = tooltip(root);
  root.append(h("div", { class: "webs" }, data.webs.map((w) => h("figure", {}, radar(w, data.errors, tip)))));
}
