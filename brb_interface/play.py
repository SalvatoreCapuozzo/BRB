"""One online test: the model runs here, everything else is done by the service.

A test is a folder in ``brb_data/tests``. A program of its own works on it, so the app can be closed, and a test that
was stopped goes on at the same step. The folder holds the settings, the progress and at the end the result. It never
holds a task: the chat is only in memory, and goes back to the service step by step.
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from . import PROTOCOL, __version__, hardware
from .adapters import endpoint, llamacpp, models
from .adapters.base import AdapterError, ContextFull, UnreadableReply, message_of
from .adapters.endpoint import Endpoint, adapter_for
from .core import gpu
from .core.paths import data_dir, home
from .core.util import read_json, utcnow, write_json, write_text
from .service import Service, ServiceError, Unreachable

SIZES = {"full": "The whole benchmark", "try": "A few practice tasks"}
ROOMS = ((2, 32768, False), (1, 32768, False), (1, 32768, True), (1, 16384, True), (1, 8192, True), (1, 4096, True))  # (chats at a time, tokens for each, exactly this many): the first that fits
FAILURES = 5  # of the model server in a row, before the test stops
ALIVE = 60  # seconds between two signs of life while the model thinks
WATCH = 5
VERSION = re.compile(r"[0-9]{8}-[0-9]{6}(-[0-9]+)?")


class Stopped(Exception):
    """The user stopped the test."""


def tests_dir() -> Path:
    return data_dir() / "tests"


def folder(name: str) -> Path:
    if not VERSION.fullmatch(name) or not (tests_dir() / name / "test.json").is_file():
        raise ValueError(f"there is no test {name!r}")
    return tests_dir() / name


def new(model: str, size: str = "full", device: str = "", key_env: str = "") -> str:
    """``device``: number of a graphics card, "cpu", or empty for the best one."""
    entry = models.model(model)
    if size not in SIZES:
        raise ValueError("the size is \"full\" or \"try\"")
    name = base = datetime.now().strftime("%Y%m%d-%H%M%S")
    number = 2
    while (tests_dir() / name).exists():
        name, number = f"{base}-{number}", number + 1
    write_json(tests_dir() / name / "test.json", {"name": name, "model": model, "title": models.title(entry), "reasoning": models.reasoning_text(model), "size": size, "device": device, "made": utcnow(), "brb_interface": __version__})
    return name


def every() -> list[str]:
    """The newest first."""
    return sorted((p.parent.name for p in tests_dir().glob("*/test.json") if VERSION.fullmatch(p.parent.name)), reverse=True)


def _alive(pid: int | None) -> bool:
    return bool(pid) and any(p == pid for p, _ in gpu.programs())


def state(name: str) -> dict:
    """{"status": "new", "running", "stopped", "error" or "finished", "done", "tasks", "says", ...}"""
    home_, s = folder(name), {}
    if (home_ / "state.json").is_file():
        s = read_json(home_ / "state.json")
    out = {"status": "new", "done": 0, "tasks": 0, "says": ""} | s
    if (home_ / "result.json").is_file():
        out["status"] = "finished"
    elif out["status"] == "running" and not _alive(s.get("pid")):
        out["status"] = "stopped"
    return out


def lines(name: str, last: int = 200) -> list[str]:
    path = folder(name) / "log.txt"
    return path.read_text(encoding="utf-8", errors="replace").splitlines()[-last:] if path.is_file() else []


def start(name: str) -> None:
    """Works on the test in a program of its own, which goes on when the app is closed."""
    place = folder(name)
    if state(name)["status"] == "running":
        return
    (place / "stop").unlink(missing_ok=True)
    command = [sys.executable, "run", name] if getattr(sys, "frozen", False) else [sys.executable, "-m", "brb_interface", "run", name]
    more = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {"start_new_session": True}
    root = str(Path(__file__).resolve().parents[1])
    with open(place / "output.txt", "ab") as stream:
        made = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, cwd=home().resolve(), env=dict(os.environ) | {"PYTHONPATH": os.pathsep.join(x for x in (root, os.environ.get("PYTHONPATH")) if x), "PYTHONIOENCODING": "utf-8"}, **more)
    write_json(place / "state.json", state(name) | {"status": "running", "pid": made.pid, "says": "starting"})


def stop(name: str) -> None:
    write_text(folder(name) / "stop", "")


# --- what is said about the model and the computer ------------------------------------------------------------------------

def about(model: str, server, adapter, parallel: int) -> dict:
    """Shown in the report. No names of the computer or of its user, no path and no address."""
    entry, computer = models.model(model), hardware.describe()
    facts = entry.get("facts") or {}
    served = isinstance(server, Endpoint)
    card = server.hardware.get("gpu")
    more = {"Precision": facts.get("quantization") or ("" if served else entry["file"].removesuffix(".gguf").rsplit("-", 1)[-1]), "Architecture": facts.get("architecture"), "Context of the model": facts.get("context"), "File": entry.get("file"), "Source of the file": entry.get("repo"),
            "Revision": entry.get("revision"), "Made from": entry.get("base_model"), "License": entry.get("license")}
    configuration = {k: v for k, v in adapter.describe().items() if k != "capabilities"}
    configuration["runtime"] = {k: v for k, v in (configuration.get("runtime") or {}).items() if k != "host"}
    through = f"llama.cpp {models.manifest()['runtime']['build']}" if not served else "a server that speaks the common chat interface"
    return {
        "model": {"name": models.title(entry), "maker": facts.get("maker"), "released": facts.get("released"), "file_date": facts.get("file_date"), "parameters": facts.get("parameters"), "active": facts.get("active"),
                  "reasoning": models.level(models.reasoning_label(model)), "sha256": entry.get("sha256") or "", "server": (server.reported or entry["name"]) if served else "", "through": through, "more": {k: str(v) for k, v in more.items() if v}},
        "configuration": configuration,
        "computer": {"System": f"{computer['system']} ({computer['machine']})", "Processor": f"{computer['processor']}, {computer['cores']} threads", "Memory": f"{computer['ram_gb']} GB" if computer["ram_gb"] else "not known",
                     "Graphics card": "not known, the model runs on a server" if served else card or ("Metal" if sys.platform == "darwin" else "none, the model ran on the processor"), "Chats at the same time": parallel},
    }


def room_for(model: str, device: str) -> tuple[int | None, bool, tuple]:
    """(graphics card, processor instead?, how many chats of which length) that fit now. Raises if not even the smallest does."""
    cpu = device == "cpu"
    cards = [] if cpu else hardware.graphics()
    if cards:
        chosen = [g for g in cards if str(g["index"]) == device] if device else sorted((g for g in cards if g["allowed"] and not g["busy"]), key=lambda g: -g["free_mib"])
        if not chosen:
            raise AdapterError("this graphics card does not exist" if device else "all graphics cards are in use. Choose one of them, or the processor")
        card = chosen[0]
        for r in ROOMS:
            if card["free_mib"] >= llamacpp.memory_needed(model, *r):
                return card["index"], False, r
        need = llamacpp.memory_needed(model, *ROOMS[-1])
        raise AdapterError(f"{models.title(models.model(model))} needs at least {need / 1024:.1f} GB on the graphics card, and {card['free_mib'] / 1024:.1f} GB are free. Close other programs, choose a smaller model, or choose the processor, which is much slower")
    memory = hardware.ram()
    for r in ROOMS[1:] if cpu or sys.platform != "darwin" else ROOMS:
        if not memory or memory["free"] / 2**20 >= llamacpp.memory_needed(model, *r) + 1024:
            return None, sys.platform != "darwin" or cpu, r
    raise AdapterError(f"this model needs about {llamacpp.memory_needed(model, *ROOMS[-1]) / 1024 + 1:.0f} GB of free memory, and {memory['free'] / 2**30:.0f} GB are free. Close other programs or choose a smaller model")


def measure(model: str, server) -> None:
    """How fast this model is here, once. With it, BRB can say beforehand how long a test takes."""
    place = data_dir() / "capability" / f"{model}.json"
    if place.is_file():
        return
    try:
        made = server.request("/completion", {"prompt": "Count slowly from one to one hundred in words:", "n_predict": 160, "ignore_eos": True, "temperature": 0}, 120)
        write_json(place, {"model": model, "probes": {"tokens_per_second": round(made["timings"]["predicted_per_second"], 1)}})
    except (OSError, KeyError, ValueError, TypeError):
        pass  # only the estimate needs it


# --- the test itself --------------------------------------------------------------------------------------------------------

class Test:
    def __init__(self, name: str, say=None, service: Service | None = None):
        self.name, self.home = name, folder(name)
        self.settings, self.lock = read_json(self.home / "test.json"), threading.RLock()
        self.model, self.say_too = self.settings["model"], say
        self.saved = read_json(self.home / "session.json") if (self.home / "session.json").is_file() else {}
        self.done, self.tasks = self.saved.get("done", 0), self.saved.get("tasks", 0)
        self.service = service or Service(self.say, self.stopping)
        self.server, self.ready, self.ended, self.quiet, self.care = None, threading.Event(), threading.Event(), threading.Event(), threading.Lock()
        self.error, self.failures, self.worked = "", 0, float(self.saved.get("worked", 0))
        self.lanes = 1

    def say(self, text: str) -> None:
        with self.lock:
            with open(self.home / "log.txt", "a", encoding="utf-8") as stream:
                stream.write(f"{datetime.now():%H:%M:%S}  {text}\n")
            self.note(says=text)
        if self.say_too:
            self.say_too(text)

    def note(self, **more) -> None:
        """What the app shows."""
        with self.lock:
            path = self.home / "state.json"
            old = read_json(path) if path.is_file() else {}
            write_json(path, old | {"pid": os.getpid(), "done": self.done, "tasks": self.tasks, "worked": round(self.worked)} | more)

    def stopping(self) -> bool:
        return self.ended.is_set() or (self.home / "stop").exists()

    # --- the model ---

    def connect(self):
        """Starts the model, or checks the connection to a server. The size of the context never ends a test: long chats are shortened (adapters/room.py)."""
        entry, device = models.model(self.model), self.settings.get("device") or ""
        if entry.get("url"):
            models.change_own(entry["id"], context_checked=None, context=None)  # its settings may have changed since the last time
            server = Endpoint(self.model, 1, 32768, self.say)
            if not endpoint.keeps_context(server, self.say):
                raise AdapterError("the server keeps too little of a chat. Give the model a larger context and start again")
            return server
        if not models.ready(entry):
            self.say(f"Downloading {models.title(entry)} from Hugging Face")
            models.download_model(entry["id"], self.say)
        index, cpu, room = self.room()
        try:
            models.server_program("cpu" if cpu else "auto")
        except FileNotFoundError:
            self.say("Downloading llama.cpp, the program that runs the model")
            models.install_runtime("cpu" if cpu else "auto", self.say)
        parallel, context, exactly = room
        server = llamacpp.Server(self.model, index, cpu, parallel, context, self.say, exactly)
        measure(self.model, server)
        if server.context < 32768:
            self.say(f"Each chat has room for {server.context:,} tokens. BRB takes old parts out of longer chats, so nothing is cut off, but this can cost points. With more free memory, the model gets more")
        return server

    def room(self) -> tuple:
        """Waits until there is room: another program may need the card for a while."""
        told = False
        while True:
            try:
                return room_for(self.model, self.settings.get("device") or "")
            except AdapterError as error:
                if not self.saved.get("session"):
                    raise  # at the first start, the user should know at once
                if not told:
                    self.say(f"Waiting: {error}")
                    told = True
            for _ in range(60):
                if self.stopping() or self.quiet.is_set():
                    raise Stopped
                time.sleep(0.5)

    def keep(self) -> None:
        """Gives the card to others when they need it, lets it cool down, and starts a server again that has stopped."""
        cool = True
        while not self.quiet.wait(WATCH):
            with self.care:
                if self.quiet.is_set():
                    return
                if (self.home / "stop").exists():
                    self.ready.set()  # nobody should wait any longer
                    self.leave()
                    return
                if isinstance(self.server, Endpoint):
                    continue
                try:
                    cool = self._look_after(self.server, cool)
                except Stopped:
                    self.ready.set()
                    return
                except (AdapterError, OSError, RuntimeError, ValueError) as error:
                    self.fail(error)

    def _look_after(self, server, cool: bool) -> bool:
        if not server.alive() or server.yield_if_needed(self.say):
            self.ready.clear()
            server.stop()
            self.server = self.connect()
            self.ready.set()
            return True
        if server.gpu is None:
            return True
        hot = gpu.too_hot(server.gpu, not cool)
        if bool(hot) == cool:
            self.note(says="The graphics card cools down for a moment" if hot else "The model works")
            (self.ready.clear if hot else self.ready.set)()
        return not hot

    def fail(self, error: Exception) -> None:
        self.error = self.error or str(error)
        self.ended.set()
        self.ready.set()

    def leave(self) -> None:
        if self.server is not None:
            self.server.stop()

    def answer(self, chat: list[dict], tools: list[dict], seed) -> tuple[dict, dict | None, int]:
        """(what is sent, the reply for our own copy of the chat, chats that were shortened)"""
        while True:
            self.ready.wait()
            if self.stopping():
                raise Stopped
            server = self.server
            adapter = self.adapters().get(threading.get_ident()) or self.adapters(new=True)
            adapter.start(seed)
            try:
                reply = adapter.respond(chat, tools)
            except UnreadableReply as error:
                return {"error": "unreadable", "text": str(error)[:300]}, None, 0
            except ContextFull as error:
                return {"error": "context", "text": str(error)[:300]}, None, 0
            except AdapterError as error:
                if self.stopping():
                    raise Stopped from error
                if server is not self.server or not self.ready.is_set() or not server.alive():
                    time.sleep(WATCH)  # it was stopped on purpose, or it starts again
                    if not isinstance(server, Endpoint):
                        continue
                self.failures += 1
                if self.failures >= FAILURES:
                    raise
                self.say(f"The model server failed, trying again: {str(error)[:200]}")
                time.sleep(5 * self.failures)
                continue
            self.failures = 0
            sent = {k: reply.get(k) for k in ("content", "prompt_tokens", "completion_tokens", "finish_reason", "reasoning_characters", "read_by_brb") if reply.get(k) is not None}
            sent["tool_calls"] = [{"id": c["id"], "name": c["name"], "raw": c["raw"], **({"broken": True} if c["arguments"] is None else {})} for c in reply.get("tool_calls") or []]
            return sent, reply, adapter.taken()

    def adapters(self, new: bool = False):
        """Each lane has its own, because it remembers what was taken out of its chat. A new server needs new ones."""
        with self.lock:
            if getattr(self, "_for", None) is not self.server:
                self._for, self._mine = self.server, {}
            if not new:
                return self._mine
            return self._mine.setdefault(threading.get_ident(), adapter_for(self.server))

    # --- the exchange ---

    def open(self) -> None:
        if self.saved.get("session"):
            self.service.session = {"session": self.saved["session"], "key": self.saved["key"]}
            return
        got = self.service.ask("open", protocol=PROTOCOL, size=self.settings["size"], about=about(self.model, self.server, adapter_for(self.server), self.server.parallel))
        self.saved = {"session": got["session"], "key": got["key"], "tasks": got["tasks"], "rules": got["rules"], "attempt": got.get("attempt")}
        write_json(self.home / "session.json", self.saved)
        self.service.session, self.tasks = {"session": got["session"], "key": got["key"]}, got["tasks"]
        self.note(rules=got["rules"])

    def lane(self, lane: int) -> None:
        """One chat after the other."""
        try:
            self._lane(lane)
        except (Stopped, Unreachable) as error:
            if not self.stopping():
                self.fail(error)
        except (ServiceError, AdapterError, OSError, ValueError, KeyError) as error:
            self.fail(error)

    def _lane(self, lane: int) -> None:
        chat, tools, q = [], [], self.service.ask("next", lane=lane, fresh=True)
        while True:
            self.progress(q)
            if self.stopping():
                raise Stopped
            if q.get("finished"):
                return
            if q.get("over") or q.get("lost"):
                q = self.service.ask("next", lane=lane, fresh=bool(q.get("lost")))
                continue
            if q.get("wait"):
                time.sleep(min(30, float(q["wait"])))
                q = self.service.ask("next", lane=lane)
                continue
            chat = list(q["messages"]) if q["fresh"] else [*chat, *q["messages"]]
            tools = q.get("tools", tools)
            with self.breathing():
                began = time.monotonic()
                sent, reply, shortened = self.answer(chat, tools, q["seed"])
                self.worked += (time.monotonic() - began) / self.lanes
            if reply:
                chat.append(message_of(reply))
            q = self.service.ask("step", lane=lane, step=q["step"], reply=sent, shortened=shortened)

    def breathing(self):
        """Says from time to time that the model still thinks."""
        test, over = self, threading.Event()

        class Breath:
            def __enter__(self):
                def tell():
                    while not over.wait(ALIVE):
                        try:
                            test.service.once({"do": "alive", **test.service.session}, 30)
                        except Exception:  # noqa: BLE001, S110 - the next step tells more
                            pass
                threading.Thread(target=tell, daemon=True).start()

            def __exit__(self, *_):
                over.set()
        return Breath()

    def progress(self, q: dict) -> None:
        with self.lock:
            done, self.tasks = q.get("done", self.done), q.get("tasks", self.tasks)
            if done == self.done and (self.home / "state.json").is_file():
                return
            self.done = done
            write_json(self.home / "session.json", self.saved | {"done": done, "tasks": self.tasks, "worked": self.worked})
            self.note(says=f"{done} of {self.tasks} tasks are done")

    def run(self) -> int:
        (self.home / "stop").unlink(missing_ok=True)
        self.note(status="running", says="starting")
        try:
            offer = self.service.hello(60)
            if offer["protocol"] != PROTOCOL:
                raise ServiceError("this program is too old for the online test. Please download BRB again")
            if self.settings["size"] == "full" and not offer["full"] and not self.saved:
                raise ServiceError("the whole benchmark is not available online at the moment. The practice tasks are")
            self.server = self.connect()
            self.ready.set()
            self.open()
            self.lanes = max(1, self.server.parallel)
            self.say(f"The model works on {self.tasks} tasks")
            threading.Thread(target=self.keep, daemon=True).start()
            threads = [threading.Thread(target=self.lane, args=(n,), daemon=True) for n in range(self.lanes)]
            [t.start() for t in threads]
            while any(t.is_alive() for t in threads):
                time.sleep(0.2)
                if self.stopping():  # the other chat may still wait for a long answer
                    self.leave()
                    end = time.monotonic() + 10
                    [t.join(max(0, end - time.monotonic())) for t in threads]
                    break
            if self.error:
                raise ServiceError(self.error)
            if self.stopping():
                raise Stopped
            self.finish()
            return 0
        except (Stopped, KeyboardInterrupt):
            self.say("Stopped. Start the test again to go on at the same step")
            self.note(status="stopped")
            return 130
        except (ServiceError, Unreachable, AdapterError, OSError, RuntimeError, ValueError, KeyError) as error:
            self.say(f"Not finished: {error}")
            self.note(status="error")
            return 1
        finally:
            self.ended.set()
            self.quiet.set()
            self.leave()

    def finish(self) -> None:
        self.quiet.set()
        with self.care:
            self.leave()
        self.say("BRB makes the report")
        while not (got := self.service.ask("result")).get("result"):
            time.sleep(3)
            if self.stopping():
                raise Stopped
        if got.get("pdf"):
            (self.home / "report.pdf").write_bytes(base64.b64decode(got["pdf"]))
        write_json(self.home / "result.json", got["result"])
        self.note(status="finished", says="finished")
        self.say(f"Finished. The report is {self.home / 'report.pdf'}")


def ask_for_place(name: str, contact: str, link: str, note: str) -> None:
    """Asks the maintainer to check the model and to list it. The only message with something personal."""
    place = folder(name)
    saved = read_json(place / "session.json")
    service = Service(lambda *_: None)
    service.session = {"session": saved["session"], "key": saved["key"]}
    service.ask("ask_for_place", patience=30, contact=contact, link=link, note=note)
    write_json(place / "asked.json", {"at": utcnow()})
