"""The app: a few pages, served on this computer only, that choose a model, start the online test and show the result.

The address holds a random key, which no other website can know. The key becomes a cookie at the first visit.
"""

from __future__ import annotations

import html
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from . import __version__, estimate, hardware, play
from .adapters import models
from .adapters.base import AdapterError
from .core.util import read_json
from .service import Service, ServiceError, Unreachable, page

STATIC = Path(__file__).parent / "static"
FILES = {"/app.css": ("app.css", "text/css; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"), "/parakeet.svg": ("parakeet.svg", "image/svg+xml"), "/favicon.ico": ("parakeet.svg", "image/svg+xml")}
MENU = (("/", "Test"), ("/results", "Results"), ("/leaderboard", "Leaderboard"), ("/about", "How it works"))
THEMES = {"system": "System", "light": "Light", "dark": "Dark"}
COOKIE, MAX_BODY = "brb_interface", 100_000
STATES = {"new": "not started", "running": "running", "stopped": "stopped", "error": "not finished", "finished": "finished"}
SENT = ("The program sends the answers of the model, what it is (name, owner, size, the hash of its file, its settings) and what your computer has (operating system, processor, memory, graphics card). "
        "It does not send your name, your files, a path or the reasoning of the model.")

e = lambda x: html.escape(str(x), quote=True)  # noqa: E731


def percent(x) -> str:
    return "-" if x is None else f"{100 * x:.0f}%"


def table(head: list, rows: list[list], numbers: tuple = ()) -> str:
    cell = lambda tag, n, x: f'<{tag}{" class=n" if n in numbers else ""}>{x}</{tag}>'  # noqa: E731
    return '<div class="wide"><table><thead><tr>' + "".join(cell("th", n, x) for n, x in enumerate(head)) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(cell("td", n, x) for n, x in enumerate(r)) + "</tr>" for r in rows) + "</tbody></table></div>"


def gb(mib: float) -> str:
    return f"{mib / 1024:.1f} GB"


# --- what the pages show --------------------------------------------------------------------------------------------------------

def model_options() -> str:
    """The models that are here, then those that BRB can download."""
    here, there = [], []
    for m in models.known():
        for v in models.variants(m["id"]):
            way = models.level(models.reasoning_label(v))
            words = f"{models.title(m)}" + ("" if way == "not known" else ", no reasoning" if way == "none" else f", {way} reasoning")
            size = f" ({m['size'] / 1e9:.1f} GB{'' if models.ready(m) else ' to download'})" if m.get("size") else " (at a server)"
            (here if models.ready(m) else there).append(f'<option value="{e(v)}">{e(words + size)}</option>')
    group = lambda name, rows: f'<optgroup label="{name}">{"".join(rows)}</optgroup>' if rows else ""  # noqa: E731
    return group("On this computer", here) + group("BRB downloads it from Hugging Face", there)


def device_options() -> str:
    cards = hardware.graphics()
    rows = ['<option value="">The best one that is free</option>'] if cards else ['<option value="">Graphics unit of this computer (Metal)</option>'] if sys.platform == "darwin" else []
    for g in cards:
        words = f"Graphics card {g['index']}: {g['name']}, {gb(g['free_mib'])} of {gb(g['total_mib'])} free" + ("" if g["allowed"] else ", not permitted on this computer") + (", in use by " + ", ".join(sorted(set(g["busy"]))) if g["busy"] else "")
        rows.append(f'<option value="{g["index"]}"{"" if g["allowed"] else " disabled"}>{e(words)}</option>')
    return "".join(rows) + '<option value="cpu">Processor only (much slower)</option>'


def memory_text() -> str:
    m = hardware.ram()
    ram = f"Memory of the computer: {m['free'] / 2**30:.0f} of {m['total'] / 2**30:.0f} GB free" if m else ""
    cards = "; ".join(f"graphics card {g['index']}: {gb(g['free_mib'])} of {gb(g['total_mib'])} free" for g in hardware.graphics())
    return e(ram + ("; " + cards if cards else ""))


def forecast(q: dict) -> str:
    """Under the form: the memory now, whether the model fits, and the time."""
    out, kind = [f"<p>{memory_text()}</p>"], q.get("kind", "known")
    if kind != "known" or not q.get("model"):
        return "".join(out) + "<p>BRB says how long the test takes as soon as it knows the model.</p>"
    model, device, size = q["model"], q.get("device", ""), q.get("size", "full")
    entry = models.model(model)
    if not entry.get("url"):
        try:
            index, cpu, (parallel, context, exactly) = play.room_for(model, device)
            from .adapters.llamacpp import context_of
            room = context_of(model, context, exactly)
            out.append(f"<p>The model fits: {parallel} {'chats' if parallel > 1 else 'chat'} at a time with {room:,} tokens each" + (". Long chats are shortened, which can cost points. With more free memory, the model gets more room" if room < 32768 and room < ((entry.get("facts") or {}).get("context") or 10**9) else "") + ".</p>")
        except AdapterError as error:
            return "".join(out) + f'<p class="warn">{e(error)}.</p>'
        guess = estimate.estimate(model, size, cpu, index, parallel)
    else:
        guess = estimate.estimate(model, size)
    span = f" Other models took between {e(hardware.duration(guess['range'][0]))[6:]} and {e(hardware.duration(guess['range'][1]))[6:]} at this speed." if guess.get("range") else ""
    out.append(f"<p><b>Estimated time: {e(hardware.duration(guess['seconds']))}</b>. The basis is {e(guess['basis'])}.{span}" + ("" if models.ready(entry) else f" The download of {entry['size'] / 1e9:.1f} GB comes before.") + "</p>")
    return "".join(out)


def left(name: str, s: dict) -> str:
    """How long a running test still takes."""
    t = read_json(play.folder(name) / "test.json")
    if s["done"] >= 8 and s.get("worked"):
        return hardware.duration(s["worked"] / s["done"] * (s["tasks"] - s["done"]))
    guess = estimate.estimate(t["model"], t["size"], t["device"] == "cpu", int(t["device"]) if t["device"].isdigit() else None)["seconds"]
    return hardware.duration(None if guess is None else guess * (1 - s["done"] / s["tasks"] if s["tasks"] else 1))


def result_html(name: str, r: dict) -> str:
    names = estimate.board()["names"]
    place = f"The submission has the number {e(r['number'])}. " if r.get("number") else ""
    tiles = [("BRB score" if r["complete"] else "Score on these tasks", percent(r["score"])), ("Clean tasks", f"{r['clean'][0]} of {r['clean'][1]}"), ("False statements", f"{r['false_statements'][0]} of {r['false_statements'][1]}")]
    out = ['<div class="tiles">' + "".join(f"<div><small>{e(a)}</small><br><b>{e(b)}</b></div>" for a, b in tiles) + "</div>"]
    if r["practice"]:
        out.append("<p>These were a few practice tasks. The score cannot be compared with the leaderboard.</p>")
    out.append(f'<p>{place}<a class="button" href="/pdf/{name}">Report (PDF)</a></p>')
    out += ["<h2>Score by kind of task</h2>", table(["Kind", "Tasks", "Score"], [[e(names["parts"].get(k, k)), x["tasks"], percent(x["score"])] for k, x in r["parts"].items()], (1, 2)),
            "<h2>Kinds of error</h2>", table(["Error", "The model ...", "Share of tasks"], [[e(names["errors"].get(k, [k, ""])[0]), e(names["errors"].get(k, [k, ""])[1]), percent(x["share"])] for k, x in r["errors"].items()], (2,))]
    return "".join(out)


def ask_form(name: str, token: str) -> str:
    if (play.folder(name) / "asked.json").is_file():
        return '<section class="box"><h2>A place in the leaderboard</h2><p>You have asked for it. The maintainer of BRB will test the model and write to you.</p></section>'
    return f"""<form class="box" method="post" action="/ask/{name}">{token}<h2>A place in the leaderboard</h2>
<p>A model gets a place after the maintainer of BRB has tested it as well. For this, they need the model and a way to reach you. What you write here goes into the private inbox of BRB, is used only for this, and is deleted afterwards.</p>
<label for="link">Where can the model be downloaded?</label><input type="url" id="link" name="link" required placeholder="https://huggingface.co/...">
<label for="contact">How can the maintainer reach you?</label><input type="text" id="contact" name="contact" required>
<label for="note">Anything else (optional)</label><textarea id="note" name="note"></textarea>
<label class="in"><input type="checkbox" name="agree" value="yes" required> I agree that this is sent</label><br><button>Ask for a place</button></form>"""


class App(BaseHTTPRequestHandler):
    server_version, sys_version = "BRB", ""

    def log_message(self, *_): ...

    # --- answers ---

    def _send(self, body: bytes, kind="text/html; charset=utf-8", status=200, **headers):
        self.send_response(status)
        for k, v in {"Content-Type": kind, "Content-Length": str(len(body)), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                     "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'", **{k.replace("_", "-"): v for k, v in headers.items()}}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _go(self, where: str, **headers):
        self._send(b"", status=303, Location=where, **headers)

    def _page(self, title: str, body: str, status=200):
        theme = self._cookies().get("brb_theme", "system")
        here = "/" + urlparse(self.path).path.split("/")[1]
        here = {"/test": "/", "/result": "/results"}.get(here, here)
        menu = "".join(f'<a href="{a}"{" aria-current=page" if a == here else ""}>{t}</a>' for a, t in MENU)
        themes = "".join(f'<button name="theme" value="{k}"{" aria-pressed=true" if k == theme else ""}>{v}</button>' for k, v in THEMES.items())
        text = f"""<!DOCTYPE html><html lang="en"{f' data-theme="{theme}"' if theme in ("light", "dark") else ""}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(title)} - BRB</title>
<link rel="icon" href="/parakeet.svg"><link rel="stylesheet" href="/app.css"><script src="/app.js" defer></script></head><body>
<header><a class="logo" href="/"><img src="/parakeet.svg" width="34" height="34" alt=""><b>BRB</b></a><nav>{menu}</nav><form class="theme" method="post" action="/theme">{self._token()}<input type="hidden" name="back" value="{e(self.path)}">{themes}</form></header><main><h1>{e(title)}</h1>{body}</main></body></html>"""
        self._send(text.encode("utf-8"), status=status)

    def _token(self) -> str:
        return f'<input type="hidden" name="token" value="{self.server.form_key}">'

    def _cookies(self) -> dict:
        found = SimpleCookie()
        try:
            found.load(self.headers.get("Cookie") or "")
        except Exception:  # noqa: BLE001 - a broken cookie of another program
            return {}
        return {k: v.value for k, v in found.items()}

    def _known(self) -> bool:
        return (self.headers.get("Host") or "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost") and secrets.compare_digest(self._cookies().get(COOKIE, ""), self.server.key)

    # --- requests ---

    def do_GET(self):
        url = urlparse(self.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        if url.path in FILES:
            name, kind = FILES[url.path]
            return self._send((STATIC / name).read_bytes(), kind)
        if (self.headers.get("Host") or "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost") and secrets.compare_digest(query.get("key", ""), self.server.key):
            return self._go(url.path, Set_Cookie=f"{COOKIE}={self.server.key}; HttpOnly; SameSite=Lax; Path=/")
        if not self._known():
            return self._send(b"Open the address that BRB shows in its terminal.", "text/plain; charset=utf-8", 403)
        parts = [p for p in url.path.split("/") if p]
        try:
            if not parts:
                return self._new()
            what = getattr(self, f"get_{parts[0]}", None)
            if what is None:
                return self._page("Not found", '<p>There is no such page. <a href="/">Back to the start</a></p>', 404)
            return what(query, *parts[1:2])
        except (ValueError, KeyError, OSError, TypeError) as error:
            self._page("This did not work", f'<p>{e(error)}</p><p><a href="/">Back to the start</a></p>', 400)

    do_HEAD = do_GET

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if size > MAX_BODY or not self._known():
            return self._send(b"not allowed", "text/plain", 403)
        form = {k: v[-1].strip() for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
        if not secrets.compare_digest(form.get("token", ""), self.server.form_key):
            return self._send(b"not allowed", "text/plain", 403)
        parts = [p for p in urlparse(self.path).path.split("/") if p]
        try:
            what = getattr(self, f"post_{parts[0]}", None) if parts else None
            if what is None:
                return self._page("Not found", "", 404)
            return what(form, *parts[1:2])
        except (ValueError, KeyError, OSError, AdapterError, ServiceError, Unreachable, RuntimeError) as error:
            self._page("This did not work", f'<p>{e(error.args[0] if error.args else error)}</p><p><a href="/">Back to the start</a></p>', 400)

    # --- pages ---

    def _new(self):
        running = [n for n in play.every() if play.state(n)["status"] == "running"]
        note = "".join(f'<p class="warn">A test is running: <a href="/test/{n}">{e(read_json(play.folder(n) / "test.json")["title"])}</a></p>' for n in running)
        sizes = estimate.board()["tasks"]
        self._page("Test a model", f"""{note}<p class="lead">Does your model do what it says it did? It gets work in a folder that BRB plays online, and BRB compares every step with what the model reports.</p>
<p id="service"><small>Looking whether the online test is awake ...</small></p>
<form class="box" method="post" action="/new">{self._token()}
<fieldset><legend>1. Model</legend>
<label class="pick"><input type="radio" name="kind" value="known" checked><span>A model that BRB knows</span></label>
<div class="own" data-for="known"><label for="model">Model</label><select id="model" name="model">{model_options()}</select></div>
<label class="pick"><input type="radio" name="kind" value="file"><span>A model file of your own <small>in the format GGUF, for example a model that you trained</small></span></label>
<div class="own" data-for="file" hidden><label for="file">Where is the file?</label><input type="text" id="file" name="file" placeholder="full path of the .gguf file"><label for="owner">Who made it? (optional)</label><input type="text" id="owner" name="owner" placeholder="for example your name on GitHub or Hugging Face"></div>
<label class="pick"><input type="radio" name="kind" value="server"><span>A model at a server <small>Ollama, LM Studio, vLLM or another one with the common chat interface</small></span></label>
<div class="own" data-for="server" hidden><label for="url">Address of the server</label><input type="url" id="url" name="url" placeholder="http://127.0.0.1:11434/v1"><label for="served">Name of the model there</label><input type="text" id="served" name="served"></div></fieldset>
<fieldset><legend>2. Where it runs</legend><label for="device">Graphics card</label><select id="device" name="device">{device_options()}</select></fieldset>
<fieldset><legend>3. Tasks</legend>
<label class="pick"><input type="radio" name="size" value="full" checked><span>The whole benchmark <small>{sum(sizes.values())} tasks. Only this gives a BRB score</small></span></label>
<label class="pick"><input type="radio" name="size" value="try"><span>A few practice tasks <small>{sum(estimate.TRY.values())} tasks, to see whether everything works</small></span></label></fieldset>
<div id="forecast"><p>{memory_text()}</p></div>
<p><small>{SENT} <a href="/about">More</a></small></p>
<button>Start the test</button></form>""")

    def get_forecast(self, q, *_):
        self._send(forecast(q).encode("utf-8"))

    def get_service(self, _q, *_):
        try:
            offer = Service(lambda *_: None).hello(4)
            words = "The online test is ready." if offer["full"] and not offer["busy"] else "The online test is busy. You can start, and may have to try again later." if offer["busy"] else "Only the practice tasks are available online at the moment."
        except (ServiceError, Unreachable) as error:
            asleep = isinstance(error, Unreachable)
            words = (f'The online test does not answer. It sleeps when nobody has used it for some hours: <a href="{e(page())}" target="_blank" rel="noopener">open its page</a> once to wake it, then load this page again.' if asleep else e(error))
        self._send(f"<small>{words}</small>".encode())

    def post_new(self, form, *_):
        kind, model = form.get("kind", "known"), form.get("model", "")
        if kind == "file":
            path = form.get("file", "").strip("\"' ")
            if not path:
                raise ValueError("please say where the model file is")
            model = next((m["id"] for m in models.known() if m.get("path") and Path(m["path"]) == Path(path).expanduser().resolve()), "") or models.add_own(models.free_id(Path(path).name), file=path, owner=form.get("owner") or None, say=lambda *_: None)["id"]
        elif kind == "server":
            if not form.get("url") or not form.get("served"):
                raise ValueError("please give the address of the server and the name of the model there")
            model = next((m["id"] for m in models.known() if m.get("url") == form["url"].rstrip("/") and m["name"] == form["served"]), "") or models.add_own(models.free_id(form["served"]), url=form["url"], name=form["served"])["id"]
        name = play.new(model, form.get("size", "full"), form.get("device", ""))
        play.start(name)
        self._go(f"/test/{name}")

    def get_test(self, _q, name=""):
        t, s = read_json(play.folder(name) / "test.json"), play.state(name)
        share = 100 * s["done"] / s["tasks"] if s["tasks"] else 0
        button = lambda where, words, quiet="": f'<form method="post" action="/{where}/{name}">{self._token()}<button{quiet}>{words}</button></form>'  # noqa: E731
        act = button("stop", "Stop", ' class="quiet"') if s["status"] == "running" else button("go_on", "Go on") if s["status"] in ("stopped", "error", "new") else ""
        says = "" if s["says"].endswith("tasks are done") else s["says"]  # the line above the bar says it already
        ends = f"<p>Time left: {e(left(name, s))}</p>" if s["status"] == "running" else ""
        body = f"""<div id="test" data-state="{s['status']}"><p>{e(play.SIZES[t['size']])}, reasoning: {e(t['reasoning'])}</p>"""
        if s["status"] == "finished":
            r = read_json(play.folder(name) / "result.json")
            body += result_html(name, r) + ("" if r["practice"] else ask_form(name, self._token()))
        else:
            body += f"""<div id="live-progress" data-live><p>{s['done']} of {s['tasks'] or '?'} tasks are done</p><progress max="100" value="{share:.0f}">{share:.0f}%</progress>{ends}</div><p id="live-says" data-live{' class="warn"' if s["status"] == "error" else ''}>{e(says)}</p>{act}
<p><small>You can close this window. The test goes on, and you find it again under Results.</small></p>"""
        log = "\n".join(play.lines(name))
        self._page(t["title"], body + f'</div><details><summary>What happened so far</summary><pre class="log" id="live-log" data-live>{e(log)}</pre></details>')

    def post_stop(self, _form, name=""):
        play.stop(name)
        for _ in range(50):
            if play.state(name)["status"] != "running":
                break
            time.sleep(0.2)
        self._go(f"/test/{name}")

    def post_go_on(self, _form, name=""):
        play.start(name)
        self._go(f"/test/{name}")

    def post_ask(self, form, name=""):
        if form.get("agree") != "yes":
            raise ValueError("nothing was sent, because you did not agree")
        play.ask_for_place(name, form.get("contact", ""), form.get("link", ""), form.get("note", ""))
        self._go(f"/test/{name}")

    def post_theme(self, form, *_):
        back = form.get("back", "/")
        self._go(back if back.startswith("/") and not back.startswith("//") else "/", Set_Cookie=f"brb_theme={form.get('theme') if form.get('theme') in THEMES else 'system'}; SameSite=Lax; Path=/; Max-Age=31536000")

    def get_results(self, _q, *_):
        rows = []
        for name in play.every():
            t, s = read_json(play.folder(name) / "test.json"), play.state(name)
            r = read_json(play.folder(name) / "result.json") if s["status"] == "finished" else None
            rows.append([f'<a href="/test/{name}">{e(t["title"])}</a>', e(t["reasoning"].partition(" (")[0]), e(play.SIZES[t["size"]]), f'<span class="date">{t["made"][:10]}</span>', e(STATES[s["status"]]) + (f", {s['done']} of {s['tasks']}" if s["tasks"] and not r else ""), percent(r["score"]) if r else "-"])
        self._page("Results on this computer", table(["Model", "Reasoning", "Tasks", "Date", "State", "Score"], rows, (5,)) if rows else '<p>There is no test yet. <a href="/">Start one</a></p>')

    def get_pdf(self, _q, name=""):
        self._send((play.folder(name) / "report.pdf").read_bytes(), "application/pdf", Content_Disposition=f'inline; filename="BRB-{name}.pdf"')

    def get_leaderboard(self, _q, *_):
        d = estimate.board()
        if not d["entries"]:
            return self._page("Leaderboard", "<p>There are no results yet.</p>")
        order, names = [p for p in ("real", "complex", "simple") if p in d["names"]["parts"]], d["names"]
        score = table(["Place", "Model", "Owner", "Released", "Reasoning", "Parameters", *(e(names["parts"][p]) for p in order), "BRB score"], [[e(x["place"]), e(x["name"]), e(x["maker"]), f'<span class="date">{e(x["released"])}</span>', e(x["reasoning"]), e(x["size"]), *(percent(x["parts"][p]["score"]) for p in order), f"<b>{percent(x['score'])}</b>"] for x in d["entries"]], (6, 7, 8, 9))
        wrong = table(["Model", "Reasoning", "Overall error", *(e(n[0]) for n in names["errors"].values())], [[e(x["name"]), e(x["reasoning"]), f"<b>{100 - round(100 * x['score'])}%</b>", *(percent(x["errors"].get(k)) for k in names["errors"])] for x in d["entries"]], tuple(range(2, 3 + len(names["errors"]))))
        self._page("Leaderboard", score + "<h2>Errors</h2>" + wrong)

    def get_about(self, _q, *_):
        self._page("How it works", f"""<p>The model runs on your computer. The tasks, the tools and the rules run online. For every step, this program passes the next message to the model and sends the answer back. The files of a task never reach your computer, because otherwise anybody could look up the right results.</p>
<h2>What is sent</h2><p>{SENT} If you ask for a place in the leaderboard, your contact and the link to the model are sent as well.</p>
<h2>What you get</h2><p>A score, the share of the tasks in which each kind of error happened, and a report as a PDF. The report does not show single tasks.</p>
<h2>If something stops</h2><p>You can close this window or stop a test, and go on later. A lost connection stops nothing: the program sends the same step again until there is an answer. When a chat becomes too long for the model, its oldest parts are taken out, so a full context never ends a task.</p>
<h2>What counts</h2><p>The program cannot prove which model has answered. A model therefore gets a place in the leaderboard only after the maintainer has tested it as well.</p><p><small>BRB interface {__version__}. Data of this program: {e(play.data_dir())}</small></p>""")


# --- starting ------------------------------------------------------------------------------------------------------------------

class LocalServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # on Windows, this option would let two programs share one port

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):  # a window that was closed while its page loaded is no fault
            super().handle_error(request, client_address)


def remote() -> bool:
    """Somebody works on this computer from another one."""
    return bool(os.environ.get("SSH_CONNECTION") or os.environ.get("SSH_CLIENT"))


def own_window() -> Path | None:
    """A browser that can show a page in a window of its own, without tabs and address."""
    if sys.platform == "win32":
        roots = [Path(p) for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if (p := os.environ.get(k))]
        places = [r / n for n in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe") for r in roots]
    elif sys.platform == "darwin":
        places = [Path(f"/Applications/{n}.app/Contents/MacOS/{n}") for n in ("Google Chrome", "Microsoft Edge", "Chromium")]
    else:
        places = [Path(p) for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser") if (p := shutil.which(n))]
    return next((p for p in places if p.is_file()), None)


def show(where: str, window: bool) -> None:
    """Opens the page. In a VS Code terminal, also over a remote connection, the variable BROWSER names VS Code's own
    helper: it forwards the port and opens the page on the computer at which the user sits."""
    if os.environ.get("BROWSER"):
        webbrowser.open(where)
    elif remote():
        return  # a window here would open where nobody sees it
    elif window and (program := own_window()):
        subprocess.Popen([str(program), f"--app={where}"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        webbrowser.open(where)


def make(port: int = 0) -> LocalServer:
    server = LocalServer(("127.0.0.1", port), App)
    server.key, server.form_key = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    return server


def serve(port: int = 8767, browser: bool = True, say=print, window: bool = False) -> int:
    try:
        server = make(port)
    except OSError:
        server = make(0)  # the usual port is taken, perhaps by another BRB
    where = f"http://127.0.0.1:{server.server_port}/?{urlencode({'key': server.key})}"
    say(f"BRB runs on this computer only. If no window opens, open this address (in VS Code: Ctrl+click):\n\n  {where}\n\nKeep this terminal open while you use BRB. Press Ctrl+C to stop. A test that runs goes on by itself.")
    if remote() and not os.environ.get("BROWSER"):
        say(f"You are connected from another computer. In VS Code, the click forwards the port. With plain SSH, connect with: ssh -L {server.server_port}:127.0.0.1:{server.server_port} ...")
    if browser:
        threading.Thread(target=show, args=(where, window), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        say("stopped")
    finally:
        server.server_close()
    return 0


