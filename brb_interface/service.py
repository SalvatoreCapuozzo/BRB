"""The connection to the online test: one JSON message out, one back. Nothing else is ever sent.

The address stands in address.json, so that the service can move without a new version of this program.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from .core.paths import home, local_config

ADDRESS = Path(__file__).resolve().parents[1] / "address.json"
SHIPPED = Path(__file__).resolve().parent / "manifests" / "address.json"
WAITS = (1, 2, 5, 10, 20, 30, 60)  # seconds between attempts; the last one is repeated
AGENT = "brb-interface"


class ServiceError(RuntimeError):
    """The service said no. Asking again does not help."""


class Unreachable(RuntimeError):
    """No answer for a long time: no network, or the app is asleep."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_, **__):
        return None  # Streamlit sends programs that use the normal address to a page for people


def address() -> str:
    """Chosen by the variable BRB_SERVICE, brb.local.json ("service") or address.json."""
    chosen = os.environ.get("BRB_SERVICE") or local_config().get("service")
    if not chosen:
        for place in (home() / "address.json", ADDRESS, SHIPPED):
            if place.is_file():
                chosen = json.loads(place.read_text(encoding="utf-8")).get("app")
                break
    if not chosen:
        raise ServiceError("this version of BRB does not know the address of the online test yet. Please download BRB again")
    return chosen.rstrip("/")


def page() -> str:
    """The page for people. Opening it wakes the app."""
    return address()


def _endpoint(base: str) -> str:
    """Streamlit's cloud answers programs only below this path; a program that runs on this computer has no such path."""
    return f"{base}/~/+/api/brb" if ".streamlit.app" in base else f"{base}/api/brb"


class Service:
    def __init__(self, say=print, stopped=lambda: False, patience: float = 6 * 3600, waits=WAITS):
        self.url, self.say, self.stopped, self.patience, self.waits = _endpoint(address()), say, stopped, patience, waits
        self.session: dict = {}

    def once(self, body: dict, timeout: float = 90) -> dict:
        request = urllib.request.Request(self.url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json", "User-Agent": AGENT})
        with urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout) as answer:
            got = json.loads(answer.read())
        if not isinstance(got, dict) or "ok" not in got:
            raise ValueError("this is not the answer of BRB")
        return got

    def ask(self, do: str, patience: float | None = None, **more) -> dict:
        """Sends the same message again until there is an answer: every step has a number, so it counts only once."""
        began, attempt, told = time.monotonic(), 0, False
        limit = self.patience if patience is None else patience
        while True:
            try:
                got = self.once({"do": do, **self.session, **more})
                if got["ok"]:
                    if told:
                        self.say("The connection is back.")
                    return got
                if not got.get("again"):
                    raise ServiceError(got.get("error") or "the service refused the message")
                why, pause = got["error"], float(got["again"])
            except (urllib.error.URLError, ConnectionError, TimeoutError, OSError, ValueError) as error:
                why, pause = _reason(error), self.waits[min(attempt, len(self.waits) - 1)]
            attempt += 1
            if time.monotonic() - began > limit:
                raise Unreachable(f"the online test does not answer ({why}). If its page says that it is asleep, wake it there and start again: {page()}")
            if attempt == 3 and not told:
                told = True
                self.say(f"The online test does not answer ({why}). BRB keeps trying. If the app is asleep, open this page once to wake it: {page()}")
            end = time.monotonic() + pause
            while time.monotonic() < end:
                if self.stopped():
                    raise Unreachable("stopped")
                time.sleep(min(0.5, max(0.01, end - time.monotonic())))

    def hello(self, patience: float = 8) -> dict:
        """What the service offers now: {"protocol", "rules", "tasks", "full", "busy"}"""
        return self.ask("hello", patience=patience)


def _reason(error: Exception) -> str:
    if isinstance(error, urllib.error.HTTPError):
        return "the app is asleep or starting" if error.code in (301, 302, 303, 307, 308, 404, 502, 503, 504) else f"error {error.code}"
    if isinstance(error, ValueError):
        return "the app is asleep or starting"
    return "no connection"
