// "Test your model": one button does everything.
//
// BRB runs on Streamlit. This page asks it for the next question, gives the question to the model on this computer and
// sends the answer back. It never holds a rule, a right answer or the name of a task.

const PROGRAMS = [
  { kind: "ollama", title: "Ollama", url: "http://127.0.0.1:11434", look: "/api/version" },
  { kind: "openai", title: "LM Studio", url: "http://127.0.0.1:1234", look: "/v1/models" },
  { kind: "openai", title: "Jan", url: "http://127.0.0.1:1337", look: "/v1/models" },
  { kind: "openai", title: "llama.cpp", url: "http://127.0.0.1:8080", look: "/v1/models" },
  { kind: "openai", title: "vLLM", url: "http://127.0.0.1:8000", look: "/v1/models" },
];
const ROOMS = [32768, 16384, 8192]; // tokens of context, the first that fits on the graphics card
const MORE_ROOM = 49152; // for a model that reasons
const KEPT = "brb-test", LAST = "brb-last";
const sleep = (ms, signal) => new Promise((go, no) => { const t = setTimeout(go, ms); signal?.addEventListener("abort", () => { clearTimeout(t); no(new Stop()); }, { once: true }); });
class Stop extends Error {}
class Problem extends Error {} // its text is for the user

const memory = {
  get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } },
  set(k, v) { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch { /* private window: the test only cannot be continued later */ } },
};

// --- the way to BRB ------------------------------------------------------------------------------------------------------

async function brb(body, signal, patient = true) {
  for (let n = 0; ; n++) {
    try {
      const r = await fetch("api/brb", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal });
      const got = await r.json();
      if (got.ok) { T.line = ""; return got; }
      if (!got.again) throw new Problem(got.error);
      if (!patient) throw new Problem(got.error);
      T.line = got.error;
      await sleep(1000 * Math.min(got.again, 30), signal);
    } catch (e) {
      if (signal?.aborted) throw new Stop();
      if (e instanceof Problem || e instanceof Stop) throw e;
      if (!patient) throw new Problem("BRB does not answer at the moment. Please load this page again.");
      if (n > 1) T.line = "The connection to BRB is interrupted. The test goes on as soon as it is back.";
      T.draw();
      await sleep(Math.min(20000, 1000 * 2 ** Math.min(n, 5)), signal);
    }
  }
}

// --- the programs on this computer ------------------------------------------------------------------------------------------

async function permission() {
  for (const name of ["loopback-network", "local-network-access"]) {
    try { return (await navigator.permissions.query({ name })).state; } catch { /* this browser has no such permission */ }
  }
  return "unknown";
}

async function get(url, path, body, ms = 8000) {
  const r = await fetch(url + path, { signal: AbortSignal.timeout(ms), ...(body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {}) });
  if (!r.ok) throw new Problem(await why(r));
  return r.json();
}

async function why(r) {
  const text = await r.text().catch(() => "");
  try { const e = JSON.parse(text).error; return (typeof e === "string" ? e : e?.message) || text; } catch { return text || `error ${r.status}`; }
}

// "found", "closed" (it runs, but does not answer this page) or "absent"
async function look(p) {
  try {
    const got = await get(p.url, p.look, null, 5000);
    return { ...p, state: "found", version: got.version || "" };
  } catch { /* it is not there, or it does not allow this page */ }
  try {
    await fetch(p.url + p.look, { mode: "no-cors", signal: AbortSignal.timeout(5000) });
    return { ...p, state: "closed" };
  } catch { return { ...p, state: "absent" }; }
}

async function models(p) {
  if (p.kind === "ollama") {
    const { models: all = [] } = await get(p.url, "/api/tags");
    const made = await Promise.all(all.map(async (m) => {
      if (m.remote_host || m.remote_model || /[:-]cloud$/.test(m.name)) return null; // it runs somewhere else
      const show = await get(p.url, "/api/show", { model: m.name }).catch(() => null);
      return show && of_ollama(p, m, show);
    }));
    return made.filter(Boolean);
  }
  const list = (await get(p.url, "/v1/models")).data || [];
  const more = p.title === "LM Studio" ? ((await get(p.url, "/api/v0/models").catch(() => ({}))).data || []) : [];
  return list.filter((m) => !/embed/i.test(m.id)).map((m) => {
    const x = more.find((y) => y.id === m.id) || {};
    return { program: p, name: m.id, digest: "", tools: true, values: null, most: x.loaded_context_length || x.max_context_length || m.meta?.n_ctx || m.max_model_len || null, sure: Boolean(m.meta?.n_ctx || m.max_model_len), // llama.cpp and vLLM say their limit and refuse a longer chat
       more: { Precision: x.quantization, Architecture: x.arch, "Context of the model": x.max_context_length } };
  });
}

function of_ollama(p, m, show) {
  const info = show.model_info || {}, most = Object.entries(info).find(([k]) => k.endsWith(".context_length"))?.[1] || null;
  const values = show.thinking?.values || (show.capabilities?.includes("thinking") ? [false, true] : null);
  return {
    program: p, name: m.name, size: m.size, digest: m.digest, tools: show.capabilities?.includes("tools"), values: values?.some(Boolean) ? values : null, most,
    parameters: info["general.parameter_count"] ? info["general.parameter_count"] / 1e9 : null,
    more: { Precision: show.details?.quantization_level, Architecture: show.details?.family, "Context of the model": most, License: info["general.license"], "File changed": (m.modified_at || "").slice(0, 10) },
  };
}

// What the user can choose: [["none", "none"], ["high", "high"]]
function ways(values) {
  if (!values) return ["none"];
  const names = values.filter((v) => typeof v === "string" && ["low", "medium", "high"].includes(v));
  return [...(values.includes(false) ? ["none"] : []), ...(names.length ? names : values.includes(true) ? ["high"] : [])];
}

const setting = (values, way) => (!values ? null : way === "none" ? false : values.includes(way) ? way : true);

// --- one answer of the model ---------------------------------------------------------------------------------------------------

async function* lines(r) {
  const reader = r.body.getReader(), decoder = new TextDecoder();
  let rest = "";
  for (;;) {
    const { done, value } = await reader.read();
    rest += decoder.decode(value || new Uint8Array(), { stream: !done });
    const parts = rest.split("\n");
    rest = done ? "" : parts.pop();
    for (const x of parts) if (x.trim()) yield x.trim();
    if (done) return;
  }
}

// The answer comes in small pieces, so that no connection waits in silence for a long time.
async function complete(p, path, body, signal, alive) {
  const r = await fetch(p.url + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), signal });
  if (!r.ok) return { error: { status: r.status, text: await why(r) } };
  return path === "/api/chat" ? ollama(r, alive) : common(r, alive);
}

async function ollama(r, alive) {
  const out = { message: { content: "", thinking: "", tool_calls: [] } };
  for await (const x of lines(r)) {
    const c = JSON.parse(x), m = c.message || {};
    if (c.error) return { error: { status: 500, text: String(c.error) } };
    out.message.content += m.content || "";
    out.message.thinking += m.thinking || "";
    out.message.tool_calls.push(...(m.tool_calls || []));
    if (c.done) Object.assign(out, { done_reason: c.done_reason, prompt_eval_count: c.prompt_eval_count, eval_count: c.eval_count, finished: true });
    alive();
  }
  if (!out.finished) throw new TypeError("the answer ended too early");
  return out;
}

async function common(r, alive) {
  const said = { content: "", reasoning_content: "", tool_calls: [] };
  let finish = null, usage = {};
  for await (const x of lines(r)) {
    if (!x.startsWith("data:")) continue;
    const text = x.slice(5).trim();
    if (text === "[DONE]") break;
    const c = JSON.parse(text), choice = c.choices?.[0], d = choice?.delta || {};
    if (c.error) return { error: { status: 500, text: c.error.message || String(c.error) } };
    said.content += d.content || "";
    said.reasoning_content += d.reasoning_content || d.reasoning || "";
    for (const t of d.tool_calls || []) {
      const call = (said.tool_calls[t.index ?? 0] ??= { function: { name: "", arguments: "" } });
      call.function.name += t.function?.name || "";
      call.function.arguments += t.function?.arguments || "";
    }
    finish = choice?.finish_reason || finish;
    usage = c.usage || usage;
    alive();
  }
  return { choices: [{ message: { ...said, tool_calls: said.tool_calls.filter(Boolean) }, finish_reason: finish || "stop" }], usage: { prompt_tokens: usage.prompt_tokens ?? null, completion_tokens: usage.completion_tokens ?? null } };
}

// --- the test --------------------------------------------------------------------------------------------------------------------

const STEPS = { find: "Find the program that runs the model", get: "Download the model", load: "Load the model and measure its speed", play: "Do the tasks", score: "Make the score and the report" };

function make() {
  return {
    roots: new Set(), data: null, phase: "start", programs: [], models: [], looked: false, looking: false, may: "unknown", step: "", line: "", wrong: "", help: "", bar: null, said: [],
    chosen: "", way: "", size: "full", other: "", state: null, facts: null, stop: null, result: null, elsewhere: false, asked: "",

    mount(root, data) {
      this.data = data;
      this.roots.add(root);
      if (!this.kept && (this.kept = memory.get(KEPT) || {}).test) Object.assign(this, { phase: this.phase === "start" ? "kept" : this.phase });
      this.last ??= memory.get(LAST);
      // The question of the browser, whether this page may reach other programs, should come when somebody is looking.
      const see = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { see.disconnect(); this.search(); } });
      see.observe(root.querySelector(".brb"));
      this.draw(true);
      return () => { see.disconnect(); this.roots.delete(root); };
    },

    async search(quiet = false) {
      if (this.looking) return;
      this.looking = true;
      if (!quiet) this.draw();
      this.may = await permission();
      this.programs = await Promise.all(PROGRAMS.map(look));
      this.may = await permission();
      const found = this.programs.filter((p) => p.state === "found");
      this.models = (await Promise.all(found.map((p) => models(p).catch(() => [])))).flat();
      Object.assign(this, { looking: false, looked: true });
      if (!this.chosen || !this.options().some((o) => o.id === this.chosen)) this.chosen = (this.options().find((o) => !o.off) || {}).id || "";
      if (this.phase === "start" || this.phase === "kept") this.draw(true);
    },

    // {id, title, note, values, model?, tag?}: models that are here, and models that BRB can download
    options() {
      const known = this.data.models, id = (m) => `${m.program.url} ${m.name}`;
      const here = this.models.map((m) => ({ id: id(m), group: `On this computer, in ${m.program.title}`, title: m.program.kind === "ollama" ? known[full(m.name)]?.name || m.name : m.name, note: [known[full(m.name)] ? m.name : "", m.size ? gb(m.size) : ""].filter(Boolean).join(", "), values: m.values, model: m, off: m.tools ? "" : "it cannot use tools" }));
      const have = new Set(this.models.filter((m) => m.program.kind === "ollama").map((m) => full(m.name)));
      const offers = Object.entries(known).filter(([tag, k]) => k.offer && !have.has(tag)).map(([tag, k]) => ({ id: tag, group: "BRB downloads it first, with Ollama", title: k.name, note: `${k.gb.toFixed(k.gb < 10 ? 1 : 0)} GB`, values: k.values, tag }));
      return [...here, ...offers, { id: "other", group: "Another model", title: "Another model from Ollama or Hugging Face", note: "", values: [false, true], tag: "" }];
    },

    // --- everything after the button ---

    async run(kept = null) {
      if (this.stop) return;
      const stop = (this.stop = new AbortController()), signal = stop.signal;
      Object.assign(this, { phase: "works", step: "find", wrong: "", help: "", bar: null, line: "", state: null, result: null, said: [], elsewhere: false, asked: "" });
      this.draw(true);
      const lock = this.awake(signal);
      try {
        if (!this.data.ready) await this.connected(signal);
        const facts = await this.prepare(kept, signal);
        await this.play(facts, kept, signal);
      } catch (e) {
        if (signal.aborted || e instanceof Stop) this.phase = memory.get(KEPT) ? "kept" : "start";
        else { console.error(e); this.wrong = e instanceof Problem ? e.message : "Something went wrong on this page. Please try again."; this.phase = "wrong"; }
      } finally {
        stop.abort();
        this.stop = null;
        this.kept = memory.get(KEPT) || {};
        lock();
        this.draw(true);
      }
    },

    async connected(signal) {
      for (;;) {
        const got = await brb({ do: "hello" }, signal);
        if (got.protocol) return;
        await sleep(3000, signal);
      }
    },

    async prepare(kept, signal) {
      const option = kept ? null : this.options().find((o) => o.id === this.chosen);
      const want = kept ? kept.facts : null;
      const tag = option?.id === "other" ? this.other.trim().replace(/^ollama (run|pull) /, "").replace(/^https?:\/\/(huggingface\.co|hf\.co)\//, "hf.co/") : option?.tag;
      if (option?.id === "other" && !tag) throw new Problem("Please write the name of the model, for example qwen3.5:4b or hf.co/owner/name.");
      const title = want ? want.title : option.model ? option.model.program.title : "Ollama";
      const program = await this.reach(PROGRAMS.find((p) => p.title === title), signal);
      const name = want ? want.name : option.model ? option.model.name : tag;
      let model = (await models(program)).find((m) => m.name === name || full(m.name) === full(name));
      if (!model) {
        if (program.kind !== "ollama") throw new Problem(`${title} does not have ${name} any more. Load it there and try again.`);
        this.go("get");
        await this.pull(program, name, signal);
        model = (await models(program)).find((m) => full(m.name) === full(name));
        if (!model) throw new Problem(`Ollama does not show ${name} after the download.`);
      }
      if (!model.tools) throw new Problem(`${name} cannot use tools, and every task needs them. Please choose another model.`);
      if (want && want.digest !== model.digest) throw new Problem(`${name} has changed since this test began. Please start a new test.`);
      this.go("load");
      const can = ways(model.values), way = want ? want.reasoning : can.includes(this.way) ? this.way : can[0];
      const facts = { program: program.kind, title: program.title, version: program.version, name: model.name, digest: model.digest, reasoning: way, think: setting(model.values, way), parameters: model.parameters, more: model.more, computer: { System: system().name, "Processor threads": navigator.hardwareConcurrency || null } };
      return { ...facts, ...(program.kind === "ollama" ? await this.load(program, model, facts, want, signal) : await this.try_out(program, model, facts, signal)), ...(want ? { context: want.context, reasoning: want.reasoning, think: want.think } : {}) };
    },

    // Waits until the program answers this page, and says what to do.
    async reach(p, signal) {
      let now = await look(p), first = true;
      while (now.state !== "found") {
        this.may = await permission();
        this.help = this.may === "denied" ? "denied" : p.kind === "ollama" ? (now.state === "closed" ? "allow" : "install") : now.state === "closed" ? "cors" : "start";
        this.needs = p.title;
        this.draw(first);
        if (first && (this.help === "install" || this.help === "allow") && system().id === "windows") this.download();
        first = false;
        await sleep(2000, signal);
        now = await look(p);
      }
      this.help = "";
      return now;
    },

    download() {
      const a = h("a", { href: "setup/windows.cmd", download: "brb-setup.cmd" });
      document.body.append(a);
      a.click();
      a.remove();
    },

    async pull(p, name, signal) {
      for (let n = 0; ; n++) {
        try {
          const r = await fetch(`${p.url}/api/pull`, { method: "POST", body: JSON.stringify({ model: name, stream: true }), signal });
          if (!r.ok) throw new Problem(`Ollama cannot download ${name}: ${await why(r)}`);
          const parts = {};
          for await (const x of lines(r)) {
            const c = JSON.parse(x);
            if (c.error) throw new Problem(`Ollama cannot download ${name}: ${c.error}`);
            if (c.total) parts[c.digest] = [c.completed || 0, c.total];
            const [had, all] = Object.values(parts).reduce(([a, b], [c1, t]) => [a + c1, b + t], [0, 0]);
            if (all) this.bar = [had / all, `${gb(had)} of ${gb(all)}`];
            this.draw();
            if (c.status === "success") { this.bar = null; return; }
          }
        } catch (e) {
          if (signal.aborted) throw new Stop();
          const network = !(e instanceof Problem) || /timeout|connection|EOF|reset|dial|lookup/i.test(e.message);
          if (!network || n > 20) throw e;
          this.line = "The download was interrupted and goes on in a moment.";
          this.draw();
          await sleep(5000, signal);
        }
      }
    },

    // The largest room for the chat with which the model still fits on the graphics card.
    async load(p, model, facts, want, signal) {
      const rooms = [...(facts.reasoning === "none" ? [] : [MORE_ROOM]), ...ROOMS].map((n) => Math.min(n, model.most || n));
      const send = async (path, body) => { const r = await fetch(p.url + path, { method: "POST", body: JSON.stringify(body), signal }); if (!r.ok) throw new Problem(`Ollama cannot load ${model.name}: ${await why(r)}`); return r.json(); };
      let context = 0, card = 0;
      for (const room of want ? [want.context] : [...rooms, null]) {
        const n = room ?? rooms[1]; // it does not fit whole, whatever the room: then it runs partly on the processor
        await send("/api/generate", { model: model.name, keep_alive: "30m", stream: false, options: { num_ctx: n } });
        const now = ((await get(p.url, "/api/ps")).models || []).find((m) => m.name === model.name);
        [context, card] = [now?.context_length || n, now?.size ? (now.size_vram || 0) / now.size : 0];
        if (card > 0.999 || !card) break; // whole on the card, or there is no card at all
      }
      const t = await send("/api/generate", { model: model.name, prompt: "Count slowly from one to one hundred in words:", stream: false, think: facts.think === null ? undefined : false, keep_alive: "30m", options: { num_ctx: context, num_predict: 160, temperature: 0 } });
      return { context, on_card: Math.min(1, card), speed: t.eval_duration ? t.eval_count / (t.eval_duration / 1e9) : null };
    },

    // Other programs say less about a model. A short question shows how fast it is, and whether it reasons.
    async try_out(p, model, facts, signal) {
      const began = performance.now();
      const got = await complete(p, "/v1/chat/completions", { model: model.name, messages: [{ role: "user", content: "Count from one to one hundred in words." }], max_tokens: 400, stream: true, stream_options: { include_usage: true } }, signal, () => {});
      if (got.error) throw new Problem(`${p.title} cannot use ${model.name}: ${got.error.text}`);
      const said = got.choices[0].message, reasons = Boolean(said.reasoning_content);
      return { reasoning: reasons ? "high" : "none", sure: Boolean(model.sure), context: Math.min(model.most || (reasons ? MORE_ROOM : ROOMS[0]), reasons ? MORE_ROOM : ROOMS[0]), speed: got.usage.completion_tokens ? got.usage.completion_tokens / ((performance.now() - began) / 1000) : null };
    },

    async play(facts, kept, signal) {
      const program = PROGRAMS.find((p) => p.title === facts.title), page = crypto.randomUUID(), size = kept ? kept.size : this.size;
      let had = { messages: [], tools: null }, seen = 0, changes = 0, asked = 0;
      this.facts = facts;
      this.go("play");
      const begin = async (test, key) => {
        const got = await brb({ do: "begin", page, size, facts, ...(test ? { test, key } : {}) }, signal);
        [had, seen, changes] = [{ messages: [], tools: null }, 0, got.changes];
        this.state = got.state;
        memory.set(KEPT, (this.kept = { test: got.test, key: got.key, size, facts, name: got.name, done: got.state.done, tasks: got.state.tasks }));
        return got;
      };
      const me = await begin(kept?.test, kept?.key), who = { test: me.test, key: me.key, page };
      const wait = (more) => brb({ do: "wait", ...who, seen, changes, ...more }, signal);
      let got = await wait();
      while (this.state.status !== "finished") {
        if (got.lost) { await begin(who.test, who.key); got = await wait(); continue; }
        if (got.elsewhere) { this.elsewhere = true; throw new Stop(); }
        changes = got.changes ?? changes;
        this.now(got.state, size, me);
        if (got.state.status === "trouble") throw new Problem(got.state.says);
        if (got.state.status === "paused") { await begin(who.test, who.key); got = await wait(); continue; }
        if (!got.question) { got = got.state.status === "finished" ? got : await wait(); continue; }
        const q = got.question, messages = [...had.messages.slice(0, q.keep), ...q.messages], tools = q.tools ?? had.tools;
        const answer = await this.model(program, q, { ...q.body, model: facts.name, messages, ...(q.has_tools ? { tools } : {}) }, signal, () => {
          if (performance.now() - asked > 60000) { asked = performance.now(); fetch("api/brb", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ do: "wait", ...who, seen: q.id, changes, hold: 0 }) }).catch(() => {}); }
        });
        if (size === "try") this.tell(q.messages, answer);
        [had, seen] = [{ messages, tools }, q.id];
        got = await brb({ do: "reply", ...who, id: q.id, answer, changes }, signal);
      }
      this.go("score");
      if (facts.program === "ollama") fetch(`${program.url}/api/generate`, { method: "POST", body: JSON.stringify({ model: facts.name, keep_alive: 0 }) }).catch(() => {}); // the memory is free again
      const end = await brb({ do: "result", ...who }, signal);
      this.result = { ...end, test: who.test, key: who.key, size };
      memory.set(LAST, (this.last = { result: end.result, test: who.test, key: who.key, size }));
      memory.set(KEPT, null);
      this.phase = "result";
    },

    // Asks the model. If its program does not answer any more, the page waits for it and asks again.
    async model(p, q, body, signal, alive) {
      for (;;) {
        try {
          const answer = await complete(p, q.path, body, signal, alive);
          this.line = "";
          return answer;
        } catch (e) {
          if (signal.aborted) throw new Stop();
          if (!(e instanceof TypeError) && !(e instanceof SyntaxError)) throw e;
          this.line = `${p.title} does not answer. Start it again, and the test goes on by itself.`;
          this.draw();
          await sleep(3000, signal);
        }
      }
    },

    now(state, size, me) {
      const before = this.state?.done;
      this.state = state;
      this.line = state.says || "";
      if (state.status === "scores") this.go("score");
      if (state.done !== before) memory.set(KEPT, (this.kept = { ...this.kept, test: me.test, key: me.key, size, done: state.done, tasks: state.tasks }));
      this.draw();
    },

    // Only for the practice tasks: what is being said.
    tell(messages, answer) {
      const m = answer.message || answer.choices?.[0].message || {}, short = (t) => (t.length > 600 ? `${t.slice(0, 600)} ...` : t);
      for (const x of messages) if (x.role === "user" || x.role === "tool") this.said.push([x.role === "user" ? "BRB, as the user" : "BRB, result of the tool", short(x.content || "")]);
      for (const c of m.tool_calls || []) this.said.push(["The model uses a tool", short(`${c.function.name} ${typeof c.function.arguments === "string" ? c.function.arguments : JSON.stringify(c.function.arguments)}`)]);
      if ((m.content || "").trim()) this.said.push(["The model", short(m.content.trim())]);
      this.said = this.said.slice(-60);
    },

    go(step) { Object.assign(this, { step, bar: null, line: "", help: "" }); this.draw(true); },

    // Browsers slow down a page that nobody looks at. A lock keeps this one awake, as far as they allow it.
    awake(signal) {
      let screen = null;
      const light = () => { if (document.visibilityState === "visible" && !signal.aborted) navigator.wakeLock?.request("screen").then((x) => { screen = x; if (signal.aborted) x.release(); }).catch(() => {}); };
      const ask = (e) => e.preventDefault();
      navigator.locks?.request("brb-test", { mode: "shared" }, () => new Promise((go) => signal.addEventListener("abort", go, { once: true }))).catch(() => {});
      document.addEventListener("visibilitychange", light);
      addEventListener("beforeunload", ask);
      light();
      return () => { document.removeEventListener("visibilitychange", light); removeEventListener("beforeunload", ask); screen?.release().catch(() => {}); };
    },

    async ended() { // the user presses Stop
      const k = memory.get(KEPT);
      this.stop?.abort();
      if (k) brb({ do: "stop", test: k.test, key: k.key }, null, false).catch(() => {});
    },

    forget() { memory.set(KEPT, null); this.kept = {}; Object.assign(this, { phase: "start", wrong: "", elsewhere: false }); this.draw(true); this.search(); },

    // --- what the user sees ---

    draw(whole = false) {
      for (const root of this.roots) {
        const at = root.querySelector(".brb");
        if (whole || !at.firstChild) {
          at.dataset.shade = shade(at);
          at.replaceChildren(...[this.phase === "start" ? view_start() : this.phase === "kept" ? view_kept() : this.phase === "wrong" ? view_wrong() : this.phase === "result" ? view_result(at) : view_works()].flat().filter(Boolean));
        }
        if (this.phase === "works") refresh(at);
      }
    },
  };
}

const full = (name) => (/:[^/]+$/.test(name) ? name : `${name}:latest`);

function system() {
  const text = `${navigator.userAgentData?.platform || ""} ${navigator.userAgent}`;
  if (/Android|iPhone|iPad|Mobile/i.test(text)) return { id: "phone", name: "a phone" };
  if (/Windows/i.test(text)) return { id: "windows", name: "Windows" };
  if (/Mac/i.test(text)) return { id: "mac", name: "macOS" };
  return { id: "linux", name: "Linux" };
}

const safari = () => /^((?!chrome|chromium|android|edg|firefox).)*safari/i.test(navigator.userAgent);
const button = (text, click, more = {}) => h("button", { type: "button", onclick: click, ...more }, text);

function found() {
  const T_ = T.programs.filter((p) => p.state === "found"), closed = T.programs.filter((p) => p.state === "closed");
  const dot = (kind, ...text) => h("div", { class: "found", role: "status" }, h("span", { class: `dot ${kind}` }), h("span", {}, ...text));
  if (T.looking || !T.looked) return dot("", "Looking for models on this computer. If your browser asks whether this page may reach other programs on this device, choose Allow.");
  if (T_.length) return dot("yes", `Found on this computer: ${T_.map((p) => `${p.title}${p.version ? ` ${p.version}` : ""} with ${count(T.models.filter((m) => m.program.title === p.title).length, "model")}`).join(", ")}.`);
  if (T.may === "denied") return dot("no", "Your browser does not let this page reach other programs. ", ...unlock());
  if (closed.length) return dot("no", `${closed.map((p) => p.title).join(" and ")} runs on this computer, but does not answer this page yet. BRB shows you how to allow it after the start.`);
  return dot("", "No program with models was found on this computer. BRB sets up Ollama after the start.");
}

const count = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const unlock = () => ["Click the symbol to the left of the address, allow \"Apps on device\" or \"Local network\", and load the page again."];

function view_start() {
  if (system().id === "phone") return h("p", {}, "Please open this page on the computer that should run the model.");
  if (safari()) return h("p", {}, "Safari does not let a page reach a program on the same computer. Please open this page in Chrome, Edge or Firefox.");
  const options = T.options(), now = options.find((o) => o.id === T.chosen) || options[0], can = ways(now.values), d = T.data;
  if (!can.includes(T.way)) T.way = can[0];
  const groups = [...new Set(options.map((o) => o.group))];
  const pick = (change) => (e) => { change(e.target.value); T.draw(true); };
  return [
    found(),
    h("div", { class: "choice" },
      h("label", {}, "Model", h("select", { onchange: pick((v) => (T.chosen = v)), "data-name": "model" }, groups.map((g) => h("optgroup", { label: g }, options.filter((o) => o.group === g).map((o) => h("option", { value: o.id, selected: o.id === now.id, disabled: Boolean(o.off) }, o.title + (o.note ? ` (${o.note})` : "") + (o.off ? `: ${o.off}` : ""))))))),
      h("label", {}, "Reasoning", h("select", { onchange: pick((v) => (T.way = v)), "data-name": "way", disabled: can.length < 2 }, can.map((w) => h("option", { value: w, selected: w === T.way }, w)))),
      h("label", {}, "Tasks", h("select", { onchange: pick((v) => (T.size = v)), "data-name": "size" }, h("option", { value: "full", selected: T.size === "full", disabled: d.full === false }, `The whole benchmark (${d.tasks.full} tasks)`), h("option", { value: "try", selected: T.size === "try" }, `Only practice (${d.tasks.try} tasks)`)))),
    now.id === "other" && h("label", {}, "Its name in Ollama's library, or its address on Hugging Face (GGUF)", h("input", { value: T.other, placeholder: "llama3.1:8b or hf.co/owner/name:Q4_K_M", oninput: (e) => (T.other = e.target.value), "data-name": "other" })),
    now.id === "other" && h("p", {}),
    h("div", { class: "row" }, button("Start the test", () => T.run(), { class: "go", "data-name": "go" }), h("span", { class: "quiet" }, now.model ? "BRB loads the model, does the tasks and makes the report." : "BRB downloads the model, does the tasks and makes the report.")),
    T.last && h("p", { class: "quiet" }, h("br"), "Your last result: ", h("a", { href: "#", onclick: (e) => { e.preventDefault(); T.result = T.last; T.phase = "result"; T.draw(true); } }, `${T.last.result.model.name}, ${percent(T.last.result.score)}`)),
  ];
}

function view_kept() {
  const k = T.kept;
  return [
    T.elsewhere && h("div", { class: "help" }, h("p", {}, "This test now runs in another window.")),
    h("p", {}, `A test of ${k.name} is not finished: ${k.done} of ${k.tasks} tasks are done.`),
    h("div", { class: "row" }, button("Go on", () => T.run(memory.get(KEPT)), { class: "go", "data-name": "again" }), button("Give it up", () => T.forget(), { "data-name": "forget" })),
  ];
}

function view_wrong() {
  const k = memory.get(KEPT);
  return [
    h("div", { class: "problem", role: "alert" }, h("p", {}, T.wrong)),
    h("div", { class: "row" }, button(k ? "Go on" : "Try again", () => T.run(k), { class: "go", "data-name": "again" }), button(k ? "Give it up" : "Back", () => T.forget(), { "data-name": "forget" })),
  ];
}

function view_works() {
  const order = Object.keys(STEPS), at = order.indexOf(T.step), option = T.options().find((o) => o.id === T.chosen);
  const needs = order.filter((k) => k !== "get" || T.step === "get" || T.loaded || (!T.kept?.test && !option?.model));
  if (T.step === "get") T.loaded = true;
  return [
    h("ol", { class: "steps" }, needs.map((k) => { const n = order.indexOf(k); return h("li", { class: n < at ? "done" : n === at ? "now" : "", "aria-current": n === at ? "step" : null }, h("span", { class: "mark" }, n < at ? "✓" : n === at ? "›" : ""), h("span", {}, STEPS[k])); })),
    helping(),
    h("div", { class: "bar", role: "progressbar", "aria-valuemin": 0, "aria-valuemax": 100, "data-name": "bar" }, h("i")),
    h("p", { "data-name": "says", role: "status" }),
    h("div", { class: "row" }, button("Stop", () => T.ended(), { "data-name": "stop" }), h("span", { class: "quiet" }, "Keep this page open. Another tab in front of it does no harm. If you close it, you can go on later.")),
    T.size === "try" && T.step === "play" && h("details", { open: true }, h("summary", {}, "What is being said"), h("div", { class: "said", "data-name": "said", tabindex: 0 })),
  ];
}

function refresh(at) {
  const bar = at.querySelector('[data-name="bar"]'), says = at.querySelector('[data-name="says"]'), said = at.querySelector('[data-name="said"]'), s = T.state;
  if (!bar) return;
  const share = T.step === "play" && s ? s.done / s.tasks : T.bar ? T.bar[0] : 0;
  bar.hidden = !(T.bar || T.step === "play");
  bar.firstChild.style.width = `${100 * share}%`;
  bar.setAttribute("aria-valuenow", Math.round(100 * share));
  const line = T.step === "play" && s ? `${s.done} of ${s.tasks} tasks are done.${s.eta !== null ? ` ${s.eta < 90 ? "About a minute" : minutes(s.eta).replace("about", "About")} left.` : ""}` : T.bar ? T.bar[1] : "";
  const text = [line, T.line].filter(Boolean).join(" ");
  if (says.textContent !== text) says.textContent = text;
  if (said && said.childElementCount !== T.said.length || said?.dataset.last !== String(T.said.at(-1)?.[1])) {
    said?.replaceChildren(...T.said.map(([who, what]) => h("div", {}, h("b", {}, who), what)));
    if (said) { said.dataset.last = String(T.said.at(-1)?.[1]); said.scrollTop = said.scrollHeight; }
  }
}

function helping() {
  if (!T.help) return null;
  const os = system().id, base = new URL("setup/", location.href).href, wait = h("p", { class: "quiet" }, "This page keeps looking, and goes on by itself as soon as it can.");
  if (T.help === "denied") return h("div", { class: "help" }, h("p", {}, "Your browser does not let this page reach other programs on this computer. ", ...unlock()));
  if (T.help === "start") return h("div", { class: "help" }, h("p", {}, `${T.needs} does not answer. Start it, and switch its local server on.`), wait);
  if (T.help === "cors") return h("div", { class: "help" }, h("p", {}, T.needs === "LM Studio" ? "LM Studio runs, but does not answer web pages yet. In LM Studio, open Developer, then Server Settings, and switch on \"Enable CORS\"." : `${T.needs} runs, but does not answer web pages yet. Allow the address ${location.origin} in its settings (CORS).`), wait);
  const what = T.help === "install" ? "installs Ollama from ollama.com and lets this page use it" : "lets this page use Ollama, and starts Ollama again";
  const command = `curl -fsSL ${base}unix.sh | sh`;
  const copy = button("Copy", async (e) => { const b = e.currentTarget; await navigator.clipboard.writeText(command).catch(() => {}); b.textContent = "Copied"; });
  return h("div", { class: "help", "data-name": "help" },
    h("p", {}, T.help === "install" ? "Ollama, the program that runs the model, is not on this computer yet, or it is not started." : "Ollama runs on this computer, but it only answers pages that you have allowed."),
    os === "windows" ? h("p", {}, "Open the file ", h("a", { href: "setup/windows.cmd", download: "brb-setup.cmd" }, "brb-setup.cmd"), ` that was just downloaded. It ${what}. If Windows asks whether you trust the file, look into it first if you like: it is a short text.`)
      : h("div", {}, h("p", {}, `Open a terminal and paste this line. It ${what}.`), h("pre", {}, command), h("p", {}, copy)),
    h("p", {}, "If your browser then asks whether this page may reach other programs on this device, choose Allow. No web page can do these two steps without you."),
    wait);
}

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
      r.pdf ||= (await brb({ do: "result", test: r.test, key: r.key }, null, false)).pdf;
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
    h("div", { class: "row" }, pdf, button("New test", () => { Object.assign(T, { phase: "start", result: null }); T.draw(true); T.search(); }, { "data-name": "new" })),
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
      await brb({ do: "ask_for_place", test: r.test, key: r.key, ...Object.fromEntries(new FormData(form)) }, null, false);
      T.asked = r.test;
      T.draw(true);
    } catch (error) { says.textContent = error.message; }
  };
  return h("form", { class: "card", onsubmit: send, style: "margin-top: 1.25rem" }, h("h3", { style: "margin-top: 0" }, "Ask for a place in the leaderboard"), h("p", {}, "BRB cannot see which model gave the answers. The maintainer therefore runs the model again before it gets a place."), field("contact", "How can the maintainer reach you?"), field("link", "Where can the model be downloaded?"), field("note", "Anything else (optional)", { long: true }), h("div", { class: "row" }, h("button", { type: "submit" }, "Send"), h("span", { role: "status" })));
}

const T = (window.__brb ??= make());

export default function ({ parentElement, data }) {
  return T.mount(parentElement, data);
}
