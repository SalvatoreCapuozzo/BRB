// Shows that a page is loading, copies texts, and keeps a page about a running test up to date. The app works without it.
"use strict";
const waiting = (event) => { if (!event.defaultPrevented) document.body.classList.add("waiting"); };
document.addEventListener("submit", waiting);
addEventListener("pageshow", () => document.body.classList.remove("waiting"));

// a running test: only the numbers and texts on the page are renewed
const test = document.getElementById("test");
if (test && test.dataset.state === "running") {
  setInterval(async () => {
    let page;
    try {
      const answer = await fetch(location.href, { cache: "no-store" });
      if (!answer.ok) return;
      page = new DOMParser().parseFromString(await answer.text(), "text/html");
    } catch {
      return; // the app was closed; the test goes on
    }
    const fresh = page.getElementById("test");
    if (!fresh || fresh.dataset.state !== test.dataset.state) return location.reload();
    for (const part of document.querySelectorAll("[data-live]")) {
      const now = page.getElementById(part.id);
      if (now && now.innerHTML !== part.innerHTML) part.replaceChildren(...now.childNodes);
    }
  }, 2500);
}

// a new test: memory, and how long the choice will take
const forecast = document.getElementById("forecast");
if (forecast) {
  const form = forecast.closest("form");
  let turn = 0;
  const ask = async () => {
    const mine = ++turn, chosen = new URLSearchParams(new FormData(form));
    try {
      const answer = await fetch(`/forecast?${chosen}`, { cache: "no-store" });
      const text = answer.ok ? await answer.text() : "";
      if (mine === turn) forecast.innerHTML = text;
    } catch { /* the app was closed */ }
  };
  form.addEventListener("change", ask);
  setInterval(() => { if (!document.hidden) ask(); }, 10000);
  ask();
}

// what belongs to another choice is hidden
const kinds = document.querySelectorAll("input[name=kind]");
const pick = () => {
  const now = document.querySelector("input[name=kind]:checked");
  for (const box of document.querySelectorAll("[data-for]")) box.hidden = !now || box.dataset.for !== now.value;
};
kinds.forEach((k) => k.addEventListener("change", pick));
pick();

// is the online test awake?
const service = document.getElementById("service");
if (service) {
  fetch("/service", { cache: "no-store" }).then((a) => a.text()).then((text) => { service.innerHTML = text; }).catch(() => {});
}
