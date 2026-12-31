"""Models behind a server that speaks the common chat interface (/v1/chat/completions with tools):
Ollama, LM Studio, vLLM, a llama-server of your own, or a provider on the internet.

BRB does not start, stop or configure such a server. It records what the server says about itself; it
cannot verify which weights run there.
"""

from __future__ import annotations

import ipaddress
import json
import os
import re
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from . import models
from .base import CAPABILITIES, SEED_RULE, THINKING_RULE, Adapter, AdapterError, ContextFull, error_of, step_seed
from .llamacpp import SAMPLING, THINK_TOKENS, LlamaCppAdapter, Server

SENT = {k: SAMPLING[k] for k in ("temperature", "top_p", "max_tokens")}  # what every such server understands
OPTIONAL = ("temperature", "top_p", "seed", "tool_choice")
WAITS = (2, 5, 15, 30, 60)  # seconds between attempts when a server is busy
LINES = (2600, 1300, 700, 270)  # the first is about 20,000 tokens, the last about 2,700. A context of 4,096 tokens is the least that BRB can work with


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_, **__):
        return None  # a key must not travel to another address


def is_local(url: str) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class Endpoint:
    """Has the same surface as the llama.cpp server that BRB starts itself."""

    def __init__(self, model_id: str, parallel: int = 1, context: int = 12288, say=print):
        self.entry, self.parallel, self.think, self.gpu = models.model(model_id), parallel, False, None
        self.context = min(context, self.entry.get("context") or context)
        self.url, self.dropped, self.hardware, self.load_seconds = self.entry["url"].rstrip("/"), [], {"gpu": None}, 0.0
        self.renamed, variable = False, self.entry.get("key_env")
        self._key = os.environ.get(variable, "") if variable else ""
        if variable and not self._key:
            raise AdapterError(f"the environment variable {variable} with the access key is not set")
        if self._key and not is_local(self.url) and urlsplit(self.url).scheme != "https":
            raise AdapterError("a key is sent only over https")
        if not is_local(self.url):
            say(f"{model_id}: the fictional tasks and the model's answers go to {urlsplit(self.url).hostname}.")
        began = time.monotonic()
        answer = self.chat({"messages": [{"role": "user", "content": "Reply with the single word READY."}], "seed": 1, **self.sampling()})  # also finds out which settings the server accepts
        self.reported, said = answer.get("model"), answer["choices"][0]["message"]
        self.think = bool(said.get("reasoning_content") or said.get("reasoning"))  # a model that reasons needs the same room as one that BRB starts itself
        say(f"{model_id}: {self.url} answers after {time.monotonic() - began:.1f} s")

    def sampling(self) -> dict:
        return SENT | ({"max_tokens": THINK_TOKENS} if self.think else {}) | (self.entry.get("sampling") or {})

    def alive(self) -> bool:
        try:
            self._send("/models", None, 10)
        except urllib.error.HTTPError:
            return True
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError, ValueError):
            return False
        return True

    def yield_if_needed(self, say=print) -> bool:
        return False

    def stop(self) -> None: ...

    def _send(self, path: str, body: dict | None, timeout: float) -> dict:
        headers = {"Content-Type": "application/json", "User-Agent": "python-urllib"} | ({"Authorization": f"Bearer {self._key}"} if self._key else {})
        request = urllib.request.Request(self.url + path, data=None if body is None else json.dumps(body).encode("utf-8"), headers=headers)
        handlers = [_NoRedirect(), *([urllib.request.ProxyHandler({})] if is_local(self.url) else [])]
        with urllib.request.build_opener(*handlers).open(request, timeout=timeout) as answer:
            return json.loads(answer.read())

    def chat(self, body: dict, timeout: float = 3600) -> dict:
        body = {"model": self.entry["name"], **body}
        waits = list(WAITS)
        while True:
            sent = {k: v for k, v in body.items() if k not in self.dropped}
            if self.renamed and "max_tokens" in sent:
                sent["max_completion_tokens"] = sent.pop("max_tokens")
            try:
                return self._send("/chat/completions", sent, timeout)
            except urllib.error.HTTPError as error:
                text = error.read()[:1200].decode("utf-8", "replace")
                if error.code in (429, 500, 502, 503, 529) and waits:
                    time.sleep(max(waits.pop(0), min(120, _seconds(error.headers.get("Retry-After")))))
                    continue
                if error.code in (400, 422):
                    if "max_completion_tokens" in text and "max_tokens" in sent:
                        self.renamed = True
                        continue
                    if refused := next((k for k in OPTIONAL if k in sent and k in text), None):
                        self.dropped.append(refused)
                        continue
                kind = error_of(text, f"{urlsplit(self.url).hostname} answered {error.code}: {text[:400]}")
                if isinstance(kind, ContextFull) and (body.get("max_tokens") or 0) > SAMPLING["max_tokens"]:
                    body["max_tokens"] = max(SAMPLING["max_tokens"], body["max_tokens"] // 2)  # some servers add the limit to the length of the chat
                    continue
                raise kind from error
            except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as error:
                raise AdapterError(f"{self.url} is not reachable: {error}") from error
            except json.JSONDecodeError as error:
                raise AdapterError(f"{self.url} did not answer with JSON; is this the address of the chat interface, usually ending in /v1?") from error


def _seconds(text) -> float:
    try:
        return float(text)
    except (TypeError, ValueError):
        return 0.0


class EndpointAdapter(LlamaCppAdapter):
    name, version = "endpoint", "0.4.0"
    thinks_as = "reasoning_content"  # the name that the server itself uses for the thinking

    def __init__(self, server: Endpoint, sampling: dict | None = None):
        self.server, self.sampling, self.seed, self.template = server, server.sampling() | (sampling or {}), None, server.entry.get("template") or {}
        self._space, self.count_tokens = None, None

    def capabilities(self):
        sources = {"messages": "server response", "tool_attempts": "runner", "committed_state": "simulator", "timing": "runner clock", "tokens": "server usage field", "model_revision": None, "cancellation": "runner, between two replies"}
        return {c: {"observed": sources[c] is not None, "source": sources[c], "reason": None if sources[c] else "the server only states a name; the weights cannot be verified"} for c in CAPABILITIES}

    def describe(self):
        e = self.server.entry
        return Adapter.describe(self) | {"model": e["id"], "family": e["family"], "weights": {"name_at_server": e["name"], "server_reports": self.server.reported}, "runtime": {"name": "endpoint", "local": is_local(self.server.url), "host": urlsplit(self.server.url).hostname, "context_per_episode": self.server.context,
                                         "parallel_episodes": self.server.parallel}, "sampling": {k: v for k, v in self.sampling.items() if k not in self.server.dropped}, "seed_rule": SEED_RULE, "earlier_thinking": THINKING_RULE, "settings_refused_by_server": self.server.dropped, "template_options": self.template, "hardware": self.server.hardware}

    def ask(self, sent, tools, whole):
        messages = [{self.thinks_as if k == "reasoning_content" else k: v for k, v in m.items()} for m in sent]
        body = {"messages": messages, **({"tools": tools, "tool_choice": "auto"} if tools else {}), "seed": step_seed(self.seed, whole), **self.sampling}
        if self.template:
            body["chat_template_kwargs"] = self.template
        answer = self.server.chat(body)
        if answer["choices"][0]["message"].get("reasoning"):
            self.thinks_as = "reasoning"
        return self.read(answer, whole)


LARGER = "Give the model a context of at least 32,768 tokens. Ollama: set OLLAMA_CONTEXT_LENGTH=32768 and restart it. LM Studio: raise 'Context Length' when loading the model. llama.cpp: start the server with -c 32768 -np 1."


def keeps_context(server, say=print) -> bool:
    """Some servers silently cut long conversations (Ollama's default is short). The start of a long text must still be known.
    If only a shorter one is kept, BRB keeps every chat below that length itself (room.py). False if not even the shortest is kept."""
    if not isinstance(server, Endpoint) or server.entry.get("context_checked"):
        return True
    name, said = server.entry["id"], ""
    for lines in LINES:
        text = "The code word is MARIGOLD.\n" + "".join(f"Line {n}: nothing of interest here.\n" for n in range(lines)) + "\nWhat is the code word in the first line? Reply with this word only."
        long = [{"role": "user", "content": text}]
        try:
            answer = EndpointAdapter(server).ask(long, [], long)  # not shortened by BRB: that is what this wants to know
        except AdapterError as error:
            if not re.search(r"context|too long|too many tokens|maximum (?:\w+ )?length", str(error), re.I):
                raise
            said = f"\n  The server said: {str(error)[:300]}"
            continue
        if "marigold" in answer["content"].lower():
            kept = answer["prompt_tokens"] or len(text) // 4
            if lines == LINES[0]:
                models.change_own(name, context_checked=kept)
                say(f"{name}: long conversations are kept ({kept} tokens tried)")
            else:
                server.context = min(server.context, max(kept, 4096))  # the room for the answer comes off this
                models.change_own(name, context_checked=kept, context=server.context)
                say(f"{name}: long conversations ARE CUT after about {kept} tokens. BRB therefore takes old parts out of long chats, which can cost the model points. {LARGER}{said}")
            return True
    say(f"{name}: long conversations DO NOT FIT, not even short ones. {LARGER}{said}")
    return False


def connect(model_id: str, gpu_index: int | None = None, cpu: bool = False, parallel: int = 1, context: int = 12288, say=print):
    """The pinned runtime for a model file; a connection for a model behind a server."""
    if models.model(model_id).get("url"):
        return Endpoint(model_id, parallel, context, say)
    return Server(model_id, gpu_index, cpu, parallel, context, say)


def adapter_for(server):
    return EndpointAdapter(server) if isinstance(server, Endpoint) else LlamaCppAdapter(server)


__all__ = ["Endpoint", "EndpointAdapter", "adapter_for", "connect", "is_local", "keeps_context"]
