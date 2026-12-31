"""The command line. Without a command it opens the app."""

from __future__ import annotations

import argparse
import sys
import time

from . import __version__, estimate, hardware, play
from .adapters import models
from .adapters.base import AdapterError
from .service import Service, ServiceError, Unreachable, address


def out(text="") -> None:
    print(text, flush=True)


def app_cmd(a) -> int:
    from .app import serve
    return serve(a.port, not a.no_browser, out, a.window)


def state(entry: dict) -> str:
    return "" if models.ready(entry) else f"  (not downloaded, {entry['size'] / 1e9:.1f} GB)"


def models_cmd(a) -> int:
    if a.action == "download":
        models.download_model(a.id, out)
    elif a.action == "add":
        entry = models.add_own(a.id, file=a.file, url=a.url, name=a.served_as, key_env=a.key_env, owner=a.owner, released=a.released, say=out)
        out(f"added {entry['id']}: {models.title(entry)}")
    elif a.action == "remove":
        models.remove_own(a.id)
        out("removed from the list; the file stays")
    else:
        for m in models.known():
            for v in models.variants(m["id"]):
                out(f"{v:32} {models.title(m)}, reasoning {models.level(models.reasoning_label(v))}{state(m)}")
    return 0


def test_cmd(a) -> int:
    name = play.new(a.model, a.size, "cpu" if a.cpu else "" if a.gpu is None else str(a.gpu))
    guess = estimate.estimate(a.model, a.size, a.cpu, a.gpu)
    out(f"Test {name}. Estimated time: {hardware.duration(guess['seconds'])} ({guess['basis']})")
    return run_cmd(argparse.Namespace(name=name))


def run_cmd(a) -> int:
    code = play.Test(a.name, out).run()
    if code == 0:
        show_cmd(a)
    return code


def show_cmd(a) -> int:
    r = play.read_json(play.folder(a.name) / "result.json")
    score = lambda x: "-" if x is None else f"{100 * x:.0f}%"  # noqa: E731
    out(f"{r['model']['name']}, reasoning {r['model']['reasoning']}: {'BRB score' if r['complete'] else 'score on these tasks'} {score(r['score'])}")
    for k, x in r["errors"].items():
        out(f"  {estimate.board()['names']['errors'].get(k, [k])[0]:18} {score(x['share'])}")
    out(f"Report: {play.folder(a.name) / 'report.pdf'}")
    return 0


def list_cmd(_a) -> int:
    for name in play.every():
        t, s = play.read_json(play.folder(name) / "test.json"), play.state(name)
        out(f"{name}  {s['status']:9} {s['done']:3} of {s['tasks'] or '?':>3} tasks  {t['title']}, {play.SIZES[t['size']].lower()}")
    return 0


def check_cmd(_a) -> int:
    """What this computer has, and whether the online test answers."""
    c, memory = hardware.describe(), hardware.ram()
    out(f"{c['system']}, {c['processor']}, {memory['free'] / 2**30:.0f} of {c['ram_gb']} GB of memory free" if memory else c["system"])
    for g in hardware.graphics():
        out(f"Graphics card {g['index']}: {g['name']}, {g['free_mib'] / 1024:.1f} of {g['total_mib'] / 1024:.0f} GB free{', in use by ' + ', '.join(g['busy']) if g['busy'] else ''}")
    began = time.monotonic()
    offer = Service(out).hello(20)
    out(f"The online test answers after {time.monotonic() - began:.1f} s: rules {offer['rules']}, {offer['tasks']['try']} practice tasks" + (f", {offer['tasks']['full']} tasks of the whole benchmark" if offer["full"] else "; the whole benchmark is not available now"))
    out(f"Address: {address()}")
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m brb_interface", description="BRB interface: test a local language model with the online Behavioral Reliability Benchmark")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command")

    def add(name, function, text):
        q = sub.add_parser(name, help=text, description=text)
        q.set_defaults(function=function)
        return q
    q = add("app", app_cmd, "Open the app")
    q.add_argument("--port", type=int, default=8767)
    q.add_argument("--no-browser", action="store_true")
    q.add_argument("--window", action="store_true", help="in a window of its own")
    q = add("models", models_cmd, "List or download models, or add your own")
    q.add_argument("action", nargs="?", default="list", choices=["list", "download", "add", "remove"])
    q.add_argument("id", nargs="?", default="")
    q.add_argument("--file", help="a model file in the format GGUF")
    q.add_argument("--url", help="a model server, for example http://127.0.0.1:11434/v1")
    q.add_argument("--served-as", help="the name of the model at that server")
    q.add_argument("--key-env", help="environment variable that holds the key of the server")
    q.add_argument("--owner", help="who made the model")
    q.add_argument("--released", help="when it was published, for example 2026-12-29")
    q = add("test", test_cmd, "Test a model in this terminal")
    q.add_argument("model")
    q.add_argument("--size", choices=list(play.SIZES), default="full")
    q.add_argument("--gpu", type=int)
    q.add_argument("--cpu", action="store_true")
    q = add("run", run_cmd, "Go on with a test that was stopped")
    q.add_argument("name")
    add("list", list_cmd, "List the tests on this computer")
    q = add("show", show_cmd, "Show the result of a test")
    q.add_argument("name")
    add("check", check_cmd, "Look at this computer and at the connection to the online test")
    return p


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles may not be UTF-8
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    given = sys.argv[1:] if argv is None else argv
    a = parser().parse_args(given or ["app", "--window"])
    try:
        return a.function(a)
    except (AdapterError, ServiceError, Unreachable, KeyError, ValueError, OSError, RuntimeError) as error:
        out(f"Error: {error.args[0] if isinstance(error, KeyError) and error.args else error}")
        return 1
    except KeyboardInterrupt:
        out("stopped")
        return 130
