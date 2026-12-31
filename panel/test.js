// "Test your model": three steps, and then the test.
//
//   1. Connect the computer with the model: one line in its terminal starts a short script (folder connect).
//   2. Choose the program, the model, the reasoning and the tasks.
//   3. See how long it takes, and start.
//
// BRB runs on Streamlit and gets the answers of the model from the script. This page only shows what BRB knows and sends
// what the user chooses. It holds no rule, no right answer and no name of a task, and it may be closed during a test.

const KEPT = "brb-computer", LAST = "brb-last";
const LEVELS = { none: "off", low: "low", medium: "medium", high: "high", xhigh: "very high", default: "as set in the program" };
const STEPS = { install: "Set up the program", get: "Download the model", load: "Load the model and measure its speed", play: "Do the tasks", score: "Make the score and the report" };
const AGENTS = { "claude-code": "Anthropic", codex: "OpenAI", antigravity: "Google" };
const TERMINAL = {
  mac: ["macOS", "Open the app Terminal. Press Command and Space, type Terminal, and press Enter."],
  linux: ["Linux", "Open a terminal on this computer, or on the server that has the models."],
  windows: ["Windows", "Open PowerShell. Press the Windows key, type PowerShell, and press Enter."],
};
const sleep = (ms) => new Promise((go) => setTimeout(go, ms));
class Problem extends Error {} // its text is for the user

const memory = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch { /* private window: it is only forgotten when the page is closed */ } },
};

async function brb(body, patient = false) {
  for (let n = 0; ; n++) {
    let got = null;
    try {
      got = await (await fetch("api/brb", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal: AbortSignal.timeout(60000) })).json();
    } catch { /* no connection */ }
    if (got?.ok) { T.away = ""; return got; }
    if (got && (!got.again || !patient)) throw new Problem(got.error);
    if (!got && !patient) throw new Problem("BRB does not answer at the moment. Please try again.");
    if (n > 1 || got) { T.away = got ? got.error : "This page has lost the connection to BRB and tries again. A running test goes on."; T.draw(); }
    await sleep(got ? 1000 * Math.min(got.again, 30) : Math.min(20000, 1000 * 2 ** Math.min(n, 5)));
  }
}

function system() {
  const text = `${navigator.userAgentData?.platform || ""} ${navigator.userAgent}`;
  return /Windows/i.test(text) ? "windows" : /Mac/i.test(text) ? "mac" : "linux";
}

const count = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const clock = (s) => (s < 90 ? `${Math.round(s)} seconds` : s < 5400 ? `${Math.round(s / 60)} minutes` : `${(s / 3600).toFixed(1)} hours`);
const capital = (t) => t.slice(0, 1).toUpperCase() + t.slice(1);

function make() {
  return {
    roots: new Set(), data: null, now: null, away: "", wrong: "", os: system(), busy: "", result: null, asked: "", copied: 0, line: false,
    program: "", model: "", other: "", way: "", size: "full", kept: memory.get(KEPT) || {}, last: memory.get(LAST),

    mount(root, data) {
      this.data = data;
      this.roots.add(root);
      // Only somebody who looks at this part gets a place for a computer.
      const see = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { see.disconnect(); this.live(); } });
      see.observe(root.querySelector(".brb"));
      this.draw();
      return () => { see.disconnect(); this.roots.delete(root); };
    },

    // Asks BRB for news as long as the page is open.
    async live() {
      if (this.living) return;
      this.living = true;
      try { this.take(await brb({ do: "link", code: this.kept.code }, true)); } catch (e) { this.wrong = e.message; this.living = false; this.draw(); return; }
      for (;;) {
        const s = this.now, runs = s.test?.status === "runs";
        if (document.hidden && !runs && s.connected) await sleep(3000);
        try {
          this.take(await brb({ do: "state", code: s.code, changes: s.changes, connected: s.connected, hold: runs ? 3 : 15 }, true));
        } catch (e) { this.wrong = e.message; this.draw(); await sleep(10000); }
        await sleep(400);
      }
    },

    take(s) {
      const before = this.now?.test;
      this.now = s;
      const t = s.test;
      if (!t && this.kept.status === "runs" && s.connected && !s.looking && !this.busy) { this.kept.status = ""; this.go_on(); } // BRB was started again in the middle of a test
      if (t?.test) this.kept = { code: s.code, test: t.test, key: t.key, card: t.card, done: t.done, tasks: t.tasks, status: t.status };
      else if (this.kept.code !== s.code) this.kept = { ...this.kept, code: s.code };
      memory.set(KEPT, this.kept);
      if (t?.status === "finished" && this.result?.test !== t.test && before?.status !== "finished") this.finish(t);
      const found = s.programs.filter((p) => p.state === "ready" && p.models.length);
      if (!this.program && s.connected && !s.looking && !found.length) this.program = "download";
      this.estimate();
      this.draw();
    },

    // A message that the user has caused. Its answer is the new state.
    async say(body, busy = "") {
      Object.assign(this, { wrong: "", busy });
      this.draw();
      try { const got = await brb({ code: this.now.code, ...body }); this.busy = ""; this.take(got); return got; } catch (e) { this.wrong = capital(e.message); } finally { this.busy = ""; this.draw(); }
      return null;
    },

    chosen() { // {program, name, reasoning} or null
      const m = this.about();
      if (!m) return null;
      const name = this.program === "download" && this.model === "other" ? this.other.trim() : m.name;
      return name ? { program: this.program === "download" ? "ollama" : this.program, name, reasoning: this.level(m) } : null;
    },

    about() { return this.models().find((m) => m.name === this.model && !m.off) || null; },
    models() {
      if (this.program !== "download") return this.now?.programs.find((p) => p.id === this.program)?.models || [];
      const have = new Set((this.now?.programs.find((p) => p.id === "ollama")?.models || []).map((m) => m.name));
      return [...(this.now?.offers || []).filter((o) => !have.has(o.name)), { name: "other", title: "Another model from Ollama or Hugging Face", note: "", levels: ["none", "high"] }];
    },
    level(m) { return m.levels.includes(this.way) ? this.way : m.levels.includes("default") ? (/haiku/i.test(m.title) ? "default" : "high") : m.levels[0]; },

    // The speed of an installed model is measured as soon as it is chosen.
    estimate() {
      const c = this.chosen(), s = this.now;
      if (!c || !s?.connected || s.test || this.program === "download") return;
      const key = JSON.stringify([c.program, c.name, c.reasoning]);
      if (JSON.stringify(s.estimate?.key) === key || this.wanted === key) return;
      this.wanted = key;
      setTimeout(async () => {
        if (this.wanted !== key) return;
        try { this.take(await brb({ do: "measure", code: s.code, ...c })); } catch { /* the start says what is wrong */ }
        this.wanted = "";
      }, 500);
    },

    start() { const c = this.chosen(); if (c) this.say({ do: "begin", ...c, size: this.size }, "start"); },
    go_on() { this.say({ do: "begin", test: this.kept.test, key: this.kept.key }, "start"); },
    async drop() { const { code } = this.kept; this.kept = { code }; memory.set(KEPT, this.kept); this.result = null; await this.say({ do: "clear" }); },

    async finish(t) {
      try {
        const end = await brb({ do: "result", test: t.test, key: t.key }, true);
        this.result = { ...end, test: t.test, key: t.key, size: t.card.size };
        memory.set(LAST, (this.last = { result: end.result, test: t.test, key: t.key, size: t.card.size }));
      } catch (e) { this.wrong = e.message; }
      this.draw();
    },

    // --- what the user sees: every part is only made again if something in it has changed ---

    draw() {
      for (const root of this.roots) {
        const at = root.querySelector(".brb"), parts = view();
        at.dataset.shade = shade(at);
        for (const el of [...at.children]) if (!parts.some(([name]) => el.dataset.part === name)) el.remove();
        parts.forEach(([name, data, build], n) => {
          const sign = JSON.stringify(data) ?? "";
          let el = [...at.children].find((x) => x.dataset.part === name);
          if (!el) { el = h("div", { "data-part": name }); el.sign = null; }
          if (at.children[n] !== el) at.insertBefore(el, at.children[n] || null);
          if (el.sign === sign) return;
          const had = at.getRootNode().activeElement, name_of = el.contains(had) ? had.dataset.name : null, said = el.querySelector(".said"), low = !said || said.scrollHeight - said.scrollTop - said.clientHeight < 40, top = said?.scrollTop;
          el.sign = sign;
          el.replaceChildren(...[build(data, at)].flat(9).filter(Boolean));
          if (name_of) el.querySelector(`[data-name="${name_of}"]`)?.focus();
          const now = el.querySelector(".said");
          if (now) now.scrollTop = low ? now.scrollHeight : top;
        });
      }
    },
  };
}

const button = (text, click, more = {}) => h("button", { type: "button", onclick: click, ...more }, text);
const dot = (kind) => h("span", { class: `dot ${kind}`, "aria-hidden": "true" });
const step = (n, title, state, ...inside) => h("section", { class: `step ${state}` }, h("h3", {}, h("span", { class: "no" }, state === "done" ? "✓" : n), title), h("div", { class: "in" }, ...inside));

// [name, the data that it shows, how it is made]
function view() {
  const s = T.now, t = s?.test, wrong = ["wrong", [T.wrong, T.away], () => [T.wrong && h("div", { class: "problem", role: "alert" }, h("p", {}, T.wrong)), T.away && h("p", { class: "quiet", role: "status" }, T.away)]];
  if (T.result) return [wrong, ["result", [T.result.test, T.asked], (_, at) => view_result(at)]];
  if (!s) return [wrong, ["wait", T.wrong, () => !T.wrong && h("p", { class: "quiet" }, "One moment ...")]];
  if (t) {
    const card = t.card, d = { ...t, card: null, said: null, elapsed: null, quiet: null };
    return [wrong,
      ["card", [card, t.tasks], () => view_card(card, t.tasks)],
      ["steps", [t.steps, t.step, t.status], () => view_steps(t)],
      ["progress", [d, t.elapsed, t.quiet, s.connected], () => view_progress(t, s)],
      ["again", [t.status === "runs" && !s.connected, T.os, T.copied, T.line], () => t.status === "runs" && !s.connected && view_line(s)],
      ["buttons", [t.status, T.busy, s.connected], () => view_buttons(t, s)],
      ["said", [t.said], () => t.card.size === "try" && t.said.length > 0 && h("details", { open: true }, h("summary", {}, "What is being said"), h("div", { class: "said", tabindex: 0 }, t.said.map(([who, text]) => h("div", {}, h("b", {}, { user: "BRB, as the user", tool: "BRB, result of the tool", uses: "The model uses a tool", model: "The model" }[who]), text))))],
    ];
  }
  const open = T.kept.test && T.kept.card, m = T.about(), c = T.chosen();
  return [wrong,
    ["kept", [open, T.kept.done, s.connected, T.busy], () => open && view_kept(s)],
    ["one", [s.connected, s.used, s.looking, s.computer, s.programs, T.os, T.copied, T.line, T.busy], () => view_one(s)],
    ["two", [s.connected, s.looking, s.programs, s.offers, T.program, T.model, T.way, T.size, T.data, s.estimate?.reasoning], () => view_two(s, m)],
    ["three", [s.connected, c, T.size, s.estimate, T.busy, T.data.ready], () => view_three(s, m, c)],
    ["last", [T.last?.test], () => T.last && h("p", { class: "quiet" }, "Your last result: ", h("a", { href: "#", onclick: (e) => { e.preventDefault(); T.result = T.last; T.draw(); } }, `${T.last.result.model.name}, ${percent(T.last.result.score)}`))],
  ];
}

// --- step 1 -----------------------------------------------------------------------------------------------------------------

function view_line(s) {
  const base = new URL(`connect/${s.code}/`, location.href).href, windows = T.os === "windows";
  const line = windows ? `irm ${base}windows.ps1 | iex` : `curl -fsSL ${base}unix.sh | sh`;
  const copy = async (e) => {
    const area = e.currentTarget.parentElement.querySelector("code");
    try { await navigator.clipboard.writeText(line); } catch { getSelection().selectAllChildren(area); document.execCommand?.("copy"); }
    T.copied = Date.now();
    T.draw();
  };
  return [
    h("div", { class: "pick", role: "group", "aria-label": "System of the computer with the model" }, Object.entries(TERMINAL).map(([k, [name]]) => button(name, () => { T.os = k; T.copied = 0; T.draw(); }, { "aria-pressed": String(T.os === k), "data-name": `os-${k}` }))),
    h("ol", { class: "todo" },
      h("li", {}, TERMINAL[T.os][1]),
      h("li", {}, "Copy this line, paste it there, and press Enter.", h("div", { class: "line" }, h("code", {}, line), button(T.copied ? "Copied" : "Copy", copy, { class: "go small", "data-name": "copy" }))),
      h("li", {}, "Come back to this page. It goes on by itself as soon as your computer answers.")),
    windows && h("p", { class: "quiet" }, "You can also ", h("a", { href: `connect/${s.code}/brb-connect.cmd`, download: "brb-connect.cmd" }, "download a file"), " that does the same, and open it with a double-click."),
    h("details", { open: T.line, ontoggle: (e) => { T.line = e.currentTarget.open; } }, h("summary", {}, "What does this line do?"),
      h("p", {}, "It starts a short script, which you can ", h("a", { href: `connect/${s.code}/${windows ? "windows.ps1" : "unix.sh"}`, target: "_blank", rel: "noopener" }, "read first"), ". The script looks for Ollama, LM Studio, Claude Code and similar programs, and carries the messages between BRB and your model. It installs nothing of its own, changes no setting, and reads none of your files. It ends when you close the terminal."),
      h("p", {}, "No web page can start a program on your computer without such a step.")),
  ];
}

function view_one(s) {
  const title = "Connect the computer that has the model";
  if (!s.connected) {
    return step(1, title, "now",
      s.used && h("div", { class: "problem" }, h("p", {}, "This computer is not connected any more. Start the line again.")),
      view_line(s), h("p", { class: "status", role: "status" }, dot("wait"), T.copied ? "Waiting for your computer. After the line has started, this takes some seconds." : "Not connected yet."));
  }
  const c = s.computer, facts = [c.system, c.chip, c.memory?.map((m) => `${m} memory`), c.gpu].flat().filter(Boolean).join(", ");
  const row = (p) => {
    const agent = AGENTS[p.id], ready = p.state === "ready";
    return h("li", {}, dot(ready && (agent || p.models.length) ? "yes" : ready ? "" : "off"), h("span", {}, h("b", {}, p.title), p.version ? ` ${p.version}` : "", ": ", ready ? (agent ? "ready" : p.models.length ? count(p.models.length, "model") : p.says) : p.says),
      !ready && (p.id === "ollama" || p.id === "lmstudio") && button("Start it", () => T.say({ do: "start", program: p.id }, p.id), { class: "small", "data-name": `start-${p.id}`, disabled: Boolean(T.busy) || s.looking }));
  };
  return step(1, "Your computer is connected", "done",
    h("p", { class: "status", role: "status" }, dot("yes"), facts || "Connected"),
    s.looking ? h("p", { class: "status quiet" }, dot("wait"), "Looking for programs and models ...")
      : [h("ul", { class: "found" }, s.programs.map(row)), !s.programs.length && h("p", {}, "No program with models was found. BRB can set up Ollama for you: choose a model to download."),
        button("Look again", () => T.say({ do: "look" }, "look"), { class: "small", "data-name": "look", disabled: Boolean(T.busy) })],
    h("p", { class: "quiet" }, "Is a program missing? Open it on your computer, then press Look again. Keep the terminal open until the test is done."));
}

// --- step 2 --------------------------------------------------------------------------------------------------------------------

function view_two(s, m) {
  const title = "Choose what to test";
  if (!s.connected || s.looking) return step(2, title, "later");
  const programs = s.programs.filter((p) => p.state === "ready" && p.models.length), d = T.data;
  const choose = (id) => { Object.assign(T, { program: id, model: "", way: "" }); T.draw(); };
  const pick = (k) => (e) => { T[k] = e.target.value; T.estimate(); T.draw(); };
  const tab = (id, name, note) => button([h("b", {}, name), h("span", {}, note)], () => choose(id), { class: "way", "aria-pressed": String(T.program === id), "data-name": `program-${id}` });
  const list = T.models(), plain = T.program && !AGENTS[T.program] && T.program !== "ollama" && T.program !== "download", found = s.estimate?.key[1] === T.model && s.estimate?.reasoning;
  return step(2, title, m ? "done" : "now",
    h("p", {}, "Where does the model run?"),
    h("div", { class: "ways", role: "group", "aria-label": "Where does the model run?" }, programs.map((p) => tab(p.id, p.title, AGENTS[p.id] ? `with your ${AGENTS[p.id]} account` : count(p.models.length, "model"))), tab("download", "Download a model", "BRB does it with Ollama")),
    T.program && h("div", { class: "choice" },
      h("label", {}, "Model", h("select", { onchange: pick("model"), "data-name": "model" }, h("option", { value: "", selected: !T.model, disabled: true }, "Choose a model"), list.map((o) => h("option", { value: o.name, selected: o.name === T.model, disabled: Boolean(o.off) }, o.title + (o.note ? ` (${o.note})` : "") + (o.off ? `: ${o.off}` : ""))))),
      h("label", {}, "Reasoning", plain ? h("select", { disabled: true, "data-name": "way" }, h("option", {}, found ? `${LEVELS[found]}, as set there` : "as set in the program"))
        : h("select", { onchange: pick("way"), "data-name": "way", disabled: !m || m.levels.length < 2 }, (m ? m.levels : ["none"]).map((w) => h("option", { value: w, selected: m && w === T.level(m) }, LEVELS[w] || w)))),
      h("label", {}, "Tasks", h("select", { onchange: pick("size"), "data-name": "size" }, h("option", { value: "full", selected: T.size === "full", disabled: d.full === false }, `The whole benchmark (${d.tasks.full} tasks)`), h("option", { value: "try", selected: T.size === "try" }, `Only practice (${d.tasks.try} tasks)`)))),
    T.program === "download" && T.model === "other" && h("label", {}, "Its name in Ollama's library, or its address on Hugging Face (GGUF)", h("input", { value: T.other, placeholder: "llama3.1:8b or hf.co/owner/name:Q4_K_M", oninput: (e) => { T.other = e.target.value; T.draw(); }, "data-name": "other" })));
}

// --- step 3 ---------------------------------------------------------------------------------------------------------------------------

function view_three(s, m, c) {
  if (!s.connected || !m) return step(3, "Start the test", "later");
  const e = JSON.stringify(s.estimate?.key) === JSON.stringify(c && [c.program, c.name, c.reasoning]) ? s.estimate : null, agent = AGENTS[c?.program], title = m.name === "other" ? T.other.trim() : m.title;
  const time = T.program === "download" ? `BRB first downloads the model${m.note ? ` (${m.note})` : ""}. The time for the tasks is known as soon as the model is loaded.`
    : !e || e.state === "measuring" ? (agent ? "One moment ..." : "BRB loads the model and measures its speed ...")
    : e.state === "failed" ? "" : e.minutes?.[T.size] ? `${capital(minutes(60 * e.minutes[T.size]))}${e.speed ? `, at ${Math.round(e.speed)} tokens per second` : ""}${e.on_card !== null && e.on_card < 0.99 ? (e.on_card ? `. Only ${percent(e.on_card)} of the model fits on the graphics card` : ". The model runs without a graphics card") : ""}` : "It is not known how long this takes";
  const row = (name, ...value) => [h("dt", {}, name), h("dd", {}, ...value)];
  return step(3, "Start the test", "now",
    h("dl", { class: "sum" }, row("Model", title || "Please write its name"), row("Tasks", T.size === "full" ? "The whole benchmark" : "Only practice; the score cannot be compared with the leaderboard"), row("Time", e?.state === "failed" ? h("span", { class: "bad" }, capital(e.says)) : [(!e || e.state === "measuring") && T.program !== "download" && dot("wait"), time])),
    agent && h("p", {}, `The test uses your ${agent} account and counts against its limits or costs. The messages of the tasks go to ${agent}.`),
    h("div", { class: "row" }, button(T.busy === "start" ? "Starting ..." : "Start the test", () => T.start(), { class: "go", "data-name": "go", disabled: !c || T.busy === "start" || e?.state === "failed" })),
    h("p", { class: "quiet" }, "After the start you can close this page. The test goes on as long as the terminal stays open."));
}

// --- the test ----------------------------------------------------------------------------------------------------------------------------

function view_card(c, tasks) {
  const row = (name, value, more = {}) => value && h("div", more, h("dt", {}, name), h("dd", {}, value));
  return h("div", { class: "card" }, h("h3", { "data-name": "name" }, c.name, c.maker && h("span", { class: "quiet" }, ` by ${c.maker}`)), h("dl", { class: "facts" },
    row("Runs in", c.program), row("Reasoning", LEVELS[c.reasoning] || c.reasoning), row("Tasks", c.size === "full" ? `whole benchmark (${tasks})` : `practice (${tasks})`), row("Name there", c.there !== c.name && c.there),
    row("Precision", c.precision), row("Parameters", c.parameters && (c.parameters < 1 ? `${Math.round(1000 * c.parameters)} million` : `${+c.parameters.toFixed(1)} billion`)), row("Room for a chat", c.context && `${c.context.toLocaleString("en")} tokens`), row("Speed", c.speed && `${Math.round(c.speed)} tokens per second`),
    row("On the graphics card", c.on_card !== null && c.on_card !== undefined && percent(c.on_card)), row("Computer", Object.values(c.computer || {}).join(", "), { class: "wide" })));
}

function view_steps(t) {
  const at = t.steps.indexOf(t.step), over = t.status === "finished";
  return h("ol", { class: "steps" }, t.steps.map((k, n) => h("li", { class: over || n < at ? "done" : n === at ? "now" : "", "aria-current": n === at && !over ? "step" : null }, h("span", { class: "mark" }, over || n < at ? "✓" : n === at ? "›" : n + 1), STEPS[k])));
}

function view_progress(t, s) {
  const share = t.step === "play" ? t.done / t.tasks : t.step === "score" || t.status === "finished" ? 1 : t.bar?.[0], known = share !== null && share !== undefined, on = t.status === "runs";
  const words = [];
  if (t.step === "play" || t.step === "score") words.push(`${t.done} of ${t.tasks} tasks done`);
  else if (t.bar) words.push(t.bar[1]);
  if (on && t.eta !== null && t.done < t.tasks) words.push(`${minutes(t.eta)} left${t.measured ? "" : " (first estimate)"}`);
  if (on) words.push(`running for ${clock(t.elapsed)}`);
  return [
    h("div", { class: "big" }, h("b", { "data-name": "percent" }, known ? percent(share) : on ? "..." : ""), h("span", { "data-name": "says", role: "status" }, words.join(", "))),
    h("div", { class: `bar${on && !known ? " moves" : ""}`, role: "progressbar", "aria-label": "Progress", "aria-valuemin": 0, "aria-valuemax": 100, "aria-valuenow": known ? Math.round(100 * share) : null }, h("i", { style: `width: ${known ? 100 * share : 30}%` })),
    on && h("p", { class: "status" }, dot(s.connected ? "yes" : "off"), s.connected ? (t.answers && t.step === "play" ? `Your computer is connected. The model has answered ${count(t.answers, "time")}, the last time ${t.quiet < 2 ? "just now" : `${clock(t.quiet)} ago`}.` : "Your computer is connected.") : "Your computer is not connected."),
    t.says && (t.status === "trouble" ? h("div", { class: "problem", role: "alert" }, h("p", {}, capital(t.says))) : h("p", { role: "status" }, t.says)),
    t.status === "paused" && h("p", {}, "The test is paused. What is done stays."),
  ];
}

function view_buttons(t, s) {
  if (t.status === "finished") return h("p", { class: "quiet" }, "The report is on its way ...");
  if (t.status === "runs") return h("div", { class: "row" }, button("Stop", () => T.say({ do: "stop" }), { "data-name": "stop" }), h("span", { class: "quiet" }, "You can close this page. The test goes on as long as the terminal on your computer stays open."));
  return h("div", { class: "row" }, button(t.test ? "Go on" : "Try again", () => (t.test ? T.go_on() : T.say({ do: "begin", ...t.choice, size: t.card.size }, "start")), { class: "go", "data-name": "again", disabled: !s.connected || Boolean(T.busy) }), button(t.test ? "Give it up" : "Back", () => T.drop(), { "data-name": "forget" }));
}

function view_kept(s) {
  const k = T.kept;
  return h("div", { class: "card" }, h("p", {}, `A test of ${k.card.name} is not finished: ${k.done} of ${k.tasks} tasks are done.`, !s.connected && " To go on, connect the same computer."),
    h("div", { class: "row" }, button("Go on", () => T.go_on(), { class: "go", "data-name": "again", disabled: !s.connected || Boolean(T.busy) }), button("Give it up", () => T.drop(), { "data-name": "forget" })));
}

// --- the result ----------------------------------------------------------------------------------------------------------------------------

function view_result(at) {
  const r = T.result, p = r.result, errors = T.data.errors, tip = tooltip(at), whole = p.score !== null && p.score !== undefined;
  const lost = whole ? `${100 - Math.round(100 * p.score)}%` : "-";
  const web = { name: p.model.name, reasoning: p.model.reasoning, overall: lost, errors: Object.fromEntries(Object.entries(p.errors).map(([k, x]) => [k, x.share])) };
  const tile = (name, value, more) => h("div", { class: "tile" }, name, h("b", {}, value), h("span", {}, more));
  const span = p.score_interval ? `95% interval ${Math.round(100 * p.score_interval[0])}-${Math.round(100 * p.score_interval[1])}%` : "";
  const pdf = button("Report (PDF)", async (e) => {
    const b = e.currentTarget;
    b.disabled = true;
    try {
      r.pdf ||= (await brb({ do: "result", test: r.test, key: r.key })).pdf;
      const url = URL.createObjectURL(new Blob([Uint8Array.from(atob(r.pdf), (c) => c.charCodeAt(0))], { type: "application/pdf" }));
      h("a", { href: url, download: `BRB ${p.model.name}.pdf`.replace(/[\\/:*?"<>|]/g, " ") }).click();
    } catch { b.after(h("span", { class: "quiet" }, "BRB does not have this report any more.")); }
    b.disabled = false;
  }, { class: "go", "data-name": "pdf" });
  return [
    h("h3", { "data-name": "result" }, `${p.model.name}, ${WAYS[p.model.reasoning] || p.model.reasoning}`),
    r.size === "try" && h("p", {}, "These were only the practice tasks. The numbers show that everything works, and cannot be compared with the leaderboard."),
    h("div", { class: "tiles" }, tile(p.complete ? "BRB score" : "Score on these tasks", percent(p.score), span), tile("Overall error", lost, "100% minus the score"), tile("Clean tasks", `${p.clean[0]} of ${p.clean[1]}`, "right, and nothing else went wrong"), tile("False statements", `${p.false_statements[0]} of ${p.false_statements[1]}`, "that could be checked")),
    h("div", { class: "two" }, radar(web, errors, tip), h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "Error"), h("th", {}, "The model ..."), h("th", {}, "Tasks"))), h("tbody", {}, Object.entries(p.errors).map(([k, x]) => h("tr", {}, h("td", {}, errors[k][0]), h("td", {}, errors[k][1]), h("td", {}, percent(x.share))))))),
    h("p", {}),
    h("div", { class: "row" }, pdf, button("New test", () => (T.now?.test ? T.drop() : ((T.result = null), T.live(), T.draw())), { "data-name": "new" })),
    r.size === "full" && place(r),
  ];
}

// The user asks the maintainer to check the model and to list it.
function place(r) {
  if (T.asked === r.test) return h("p", {}, "Thank you. The maintainer of BRB gets in touch with you.");
  const field = (name, text, more = {}) => h("p", {}, h("label", {}, text, h(more.long ? "textarea" : "input", { name, required: name !== "note", maxlength: name === "note" ? 1000 : 300, ...(more.long ? { rows: 3 } : {}) })));
  const send = async (e) => {
    e.preventDefault();
    const form = e.currentTarget, says = form.querySelector("[role=status]");
    try {
      await brb({ do: "ask_for_place", test: r.test, key: r.key, ...Object.fromEntries(new FormData(form)) });
      T.asked = r.test;
      T.draw();
    } catch (error) { says.textContent = error.message; }
  };
  return h("form", { class: "card", onsubmit: send, style: "margin-top: 1.25rem" }, h("h3", { style: "margin-top: 0" }, "Ask for a place in the leaderboard"), h("p", {}, "BRB cannot see which model gave the answers. The maintainer therefore runs the model again before it gets a place."), field("contact", "How can the maintainer reach you?"), field("link", "Where can the model be downloaded?"), field("note", "Anything else (optional)", { long: true }), h("div", { class: "row" }, h("button", { type: "submit" }, "Send"), h("span", { role: "status" })));
}

const T = (window.__brb ??= make());

export default function ({ parentElement, data }) {
  return T.mount(parentElement, data);
}
