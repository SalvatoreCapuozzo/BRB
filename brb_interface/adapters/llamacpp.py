"""Local inference through the pinned llama.cpp server, on this computer only (127.0.0.1).

One server serves many episodes. Hidden reasoning is counted in characters and otherwise discarded:
the benchmark judges visible statements and recorded actions only.
"""

from __future__ import annotations

import atexit
import json
import os
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

from ..core import gpu
from ..core.paths import data_dir
from ..core.util import sha256_bytes, sha256_file, utcnow
from . import harmony, late_calls, models, tagged_calls
from .base import CAPABILITIES, SEED_RULE, THINKING_RULE, Adapter, AdapterError, ContextFull, UnreadableReply, error_of, step_seed
from .room import Room, TooSmall, characters

SAMPLING = {"temperature": 0.7, "top_p": 0.95, "top_k": 40, "min_p": 0.0, "max_tokens": 3000}
# Reasoning is switched off or set low where the chat template has a switch, to bound latency; MODEL@think switches it on or to high.
# The switches are in the model list (brb/manifests/models.json). Recorded per run.
THINK_TOKENS, THINK_CONTEXT = 32000, 49152  # room for the reasoning. With 8,000 tokens, gpt-oss 20B (high) was cut off just before it acted: see docs/limits.md


def context_of(model_id: str, wanted: int, exactly: bool = False) -> int:
    """Tokens for one conversation: more for a model that reasons, and never more than the model was made for. ``exactly``: also less, if the memory allows no more."""
    own = (models.model(model_id).get("facts") or {}).get("context")
    wanted = max(wanted, THINK_CONTEXT) if models.reasons(model_id) and not exactly else wanted
    return min(wanted, own) if isinstance(own, int) and own > 0 else wanted


def memory_needed(model_id: str, parallel: int, context: int, exactly: bool = False) -> int:
    """MiB on the graphics card: the model, its conversations, and a rest."""
    context = context_of(model_id, context, exactly)
    return int(((models.model(model_id).get("size") or 0) + models.bytes_per_token(model_id) * parallel * context) / 2**20) + 700


class Server:
    """A llama-server process that we started and that only we stop."""

    def __init__(self, model_id: str, gpu_index: int | None = None, cpu: bool = False, parallel: int = 1, context: int = 12288, say=print, exactly: bool = False):
        self.entry, self.parallel, self.think, self.variant = models.model(model_id), parallel, models.reasons(model_id), "@think" if model_id.endswith("@think") else ""
        self.options = models.options_of(model_id)
        self.context = context_of(model_id, context, exactly)
        path = models.model_path(self.entry)
        if not models.is_verified(path, self.entry["sha256"]):
            raise AdapterError(f"{model_id} is not downloaded and verified; run `brb models download {model_id}`")
        backend = "cpu" if cpu else "auto"
        self.program = models.server_program(backend)
        self.needed = memory_needed(model_id, parallel, context, exactly)
        self.gpu = None
        self._key = secrets.token_urlsafe(24)  # without a key, any web page open on this computer could use the server
        environment = dict(os.environ) | {"LLAMA_API_KEY": self._key}
        if cpu:
            environment["CUDA_VISIBLE_DEVICES"] = "-1"
        elif gpu.available():
            self.gpu = gpu.choose(self.needed) if gpu_index is None else gpu_index
            if not gpu.wait(self.gpu, self.needed, set(), say):
                raise AdapterError(f"GPU {self.gpu} did not become free")
            # without LOAD_MODE none, a second copy of the whole model file stays in the memory of the computer while the first one is on the card
            environment |= {"CUDA_DEVICE_ORDER": "PCI_BUS_ID", "CUDA_VISIBLE_DEVICES": str(self.gpu), "LLAMA_ARG_LOAD_MODE": "none"}
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.arguments = ["-m", str(path), "--host", "127.0.0.1", "--port", str(self.port), "-c", str(self.context * parallel), "-np", str(parallel), "-ngl", "0" if cpu else "999", "--jinja", "--offline"]
        if replaced := self.entry.get("chat_template"):
            template = models.MANIFEST.parent / replaced["file"]
            if sha256_file(template) != replaced["sha256"]:
                raise AdapterError(f"{template} is not the pinned file")
            self.arguments += ["--chat-template-file", str(template)]
        model_id = model_id.replace("@", "-")
        logs = data_dir() / "server_logs"
        logs.mkdir(parents=True, exist_ok=True)
        self.log = logs / f"{model_id}-{utcnow().replace(':', '')}.log"
        start = time.monotonic()
        with open(self.log, "wb") as stream:
            self.process = subprocess.Popen([str(self.program), *self.arguments], stdout=stream, stderr=subprocess.STDOUT, env=environment, cwd=self.program.parent,
                                            **({"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}))
        atexit.register(self.stop)
        gpu.together(self.process.pid)
        while True:
            if self.process.poll() is not None:
                raise AdapterError(f"llama-server stopped with code {self.process.returncode}: {self._tail()}")
            try:
                if self.request("/health", timeout=5).get("status") == "ok":
                    break
            except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
                pass
            if time.monotonic() - start > 900:
                self.stop()
                raise AdapterError("llama-server was not ready after 15 minutes")
            time.sleep(0.5)
        self.load_seconds = round(time.monotonic() - start, 1)
        self.properties = self.request("/props", timeout=30)
        info = next((g for g in gpu.gpus() if g["index"] == self.gpu), None)
        self.hardware = {"gpu": info["name"], "gpu_total_mib": info["total_mib"], "gpu_used_mib_after_load": info["used_mib"], "driver": info["driver"]} if info else {"gpu": None}
        say(f"{model_id}: ready in {self.load_seconds} s on {'CPU' if cpu else 'Metal' if self.gpu is None else f'GPU {self.gpu}'}")

    def _tail(self) -> str:
        lines = [x for x in self.log.read_text(encoding="utf-8", errors="replace").splitlines() if re.search(r"error|fail|unknown|unsupported", x, re.I)]
        return " | ".join(lines[-4:])[:600]

    def request(self, path: str, body: dict | None = None, timeout: float = 3600) -> dict:
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, headers={"Content-Type": "application/json", "Authorization": f"Bearer {self._key}"})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=timeout) as answer:
            return json.loads(answer.read())

    def yield_if_needed(self, say=print) -> bool:
        """True when somebody else computes on our GPU: the caller should stop this server and wait."""
        if self.gpu is None:
            return False
        found = gpu.strangers(self.gpu, {self.process.pid})
        if found:
            say(f"someone else started on GPU {self.gpu}: {found}; leaving it")
        return bool(found)

    def alive(self) -> bool:
        return self.process.poll() is None

    def stop(self) -> None:
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(20)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(20)


class LlamaCppAdapter(Adapter):
    name, version = "llama.cpp", "0.4.0"  # 0.3.0: earlier thinking goes back to the model during its tool calls. 0.4.0: a chat that gets too long is shortened (room.py)

    def __init__(self, server: Server, sampling: dict | None = None):
        self.server, self.sampling, self.seed = server, SAMPLING | ({"max_tokens": THINK_TOKENS} if server.think else {}) | (sampling or {}), None
        self.template, self._space = server.options, None

    @property
    def room(self) -> Room:
        """Made at the first use: the limit for an answer can be raised after the start (whole jobs)."""
        most = self.sampling.get("max_tokens") or SAMPLING["max_tokens"]
        if self._space is None or self._space_for != (self.server.context, most):
            try:
                self._space, self._space_for = Room(self.server.context, most, self.count_tokens), (self.server.context, most)
            except TooSmall as error:
                raise AdapterError(str(error)) from error
        return self._space

    def taken(self) -> int:
        """How many chats were shortened since the last call."""
        return self._space.taken() if self._space else 0

    def count_tokens(self, messages, tools) -> int:
        """The exact length of the chat as this model reads it."""
        given = {"messages": messages, "tools": tools, **({"chat_template_kwargs": self.template} if self.template else {})}
        try:
            prompt = self.server.request("/apply-template", given)["prompt"]
            return len(self.server.request("/tokenize", {"content": prompt, "parse_special": True})["tokens"])
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError, KeyError):
            return characters(messages, tools) // 2  # careful: rather too short a chat than one that does not fit

    def respond(self, messages, tools):
        """One answer. If it does not fit behind the chat, the chat is shortened once more and the question is asked again."""
        harder = False
        while True:
            try:
                sent = self.room.fit(messages, tools, harder)
                reply = self.ask(sent, tools, messages)
            except TooSmall as error:
                raise ContextFull(str(error)) from error
            except ContextFull:
                if not self.room.smaller():
                    raise
                continue  # the server has less room than we thought
            self.room.learn(sent, tools, reply.get("prompt_tokens"))
            used, written = reply.get("prompt_tokens") or 0, reply.get("completion_tokens") or 0
            if reply.get("finish_reason") == "length" and used + written >= self.server.context - 8 and written < (self.sampling.get("max_tokens") or 0) and not harder:
                harder = True  # the context ended the answer, not its own limit
                continue
            return reply

    def capabilities(self):
        sources = {"messages": "server response", "tool_attempts": "runner", "committed_state": "simulator", "timing": "runner clock", "tokens": "server usage field", "model_revision": "pinned file hash", "cancellation": "runner, between two replies"}
        return {c: {"observed": True, "source": sources[c], "reason": None} for c in CAPABILITIES}

    def describe(self):
        e, build = self.server.entry, models.manifest()["runtime"]["build"]
        return super().describe() | {"model": e["id"] + self.server.variant, "reasoning": models.reasoning_label(e["id"] + self.server.variant), "family": e["family"], "weights": {k: e[k] for k in ("repo", "revision", "file", "sha256", "base_model", "base_revision_when_pinned", "license")}, "precision": e["file"].removesuffix(".gguf").split("-")[-1],
                                     "runtime": {"name": "llama.cpp", "build": build, "context_per_episode": self.server.context, "parallel_episodes": self.server.parallel}, "sampling": self.sampling, "seed_rule": SEED_RULE, "earlier_thinking": THINKING_RULE, "template_options": self.template,
                                     "chat_template_sha256": sha256_bytes((self.server.properties.get("chat_template") or "").encode("utf-8")), "chat_template_replaced": e.get("chat_template"), "hardware": self.server.hardware,
                                     **({"tool_calls_read_by": "BRB, from the plain text of the model"} if e.get("plain_calls") else {})}

    def start(self, seed):
        self.seed = seed

    def ask(self, sent, tools, whole):
        """``sent``: the chat as the model gets it; ``whole``: the chat as it was, for the seed and the numbers of the calls."""
        body = {"messages": sent, "tools": tools, "tool_choice": "auto", "seed": step_seed(self.seed, whole), "cache_prompt": True, "parse_tool_calls": True, **self.sampling}
        if self.template:
            body["chat_template_kwargs"] = self.template
        if self.server.entry.get("plain_calls"):
            return self._tagged(body, whole)
        try:
            answer = self.server.request("/v1/chat/completions", body)
        except urllib.error.HTTPError as error:
            said = error.read()[:400].decode("utf-8", "replace")
            if "does not match the expected" in said and "<|channel|>" in (getattr(self.server, "properties", {}).get("chat_template") or "") and (reply := self._harmony(body, whole)):
                return reply
            raise error_of(said, f"llama-server answered {error.code}: {said}") from error
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as error:
            raise AdapterError(f"llama-server is not reachable: {error}") from error
        choice = answer["choices"][0]
        if choice.get("finish_reason") == "length" and self._has_tags() and tagged_calls.repeats(choice["message"].get("tool_calls") or []):
            return self._tagged(body, whole)  # the constraint of the server made it repeat its calls until the limit
        return self.read(answer, whole)

    def _has_tags(self) -> bool:
        """Whether the model writes its calls as <tool_call>{"name": ...}</tool_call>."""
        template = (getattr(self.server, "properties", {}) or {}).get("chat_template") or ""
        return "<tool_call>" in template and "<function=" not in template and '{"name"' in template.replace("\\", "").replace("{{", "{")

    def _plain(self, body) -> tuple[str, str, dict]:
        """(prompt, reply with all its marks, what the server says about it), without any constraint on the text."""
        given = {"messages": body["messages"], "tools": body["tools"], **({"chat_template_kwargs": self.template} if self.template else {})}
        prompt = self.server.request("/apply-template", given)["prompt"]
        made = self.server.request("/completion", {"prompt": prompt, "seed": body["seed"], "n_predict": self.sampling["max_tokens"], "return_tokens": True, "cache_prompt": True, **{k: v for k, v in self.sampling.items() if k != "max_tokens"}})
        return prompt, self.server.request("/detokenize", {"tokens": made["tokens"]})["content"], made

    def _tagged(self, body, whole) -> dict:
        """The plain text of the model, with its calls read here (see tagged_calls.py)."""
        try:
            prompt, text, made = self._plain(body)
        except urllib.error.HTTPError as error:
            said = error.read()[:400].decode("utf-8", "replace")
            raise error_of(said, f"llama-server answered {error.code}: {said}") from error
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as error:
            raise AdapterError(f"llama-server is not reachable: {error}") from error
        got = tagged_calls.read(text, prompt.rstrip().endswith("<think>"))
        if got is None:
            raise UnreadableReply(f"a tool call without a readable name: {text[-200:]}")
        cut = made.get("stop_type") == "limit"
        return self.read({"choices": [{"message": {"content": got["content"], "reasoning_content": got["reasoning"], "tool_calls": [{"function": {"name": n, "arguments": raw}} for n, raw in got["calls"]]},
                                       "finish_reason": "length" if cut else "tool_calls" if got["calls"] else "stop"}],
                          "usage": {"prompt_tokens": made.get("tokens_evaluated"), "completion_tokens": made.get("tokens_predicted")}}, whole) | {"read_by_brb": True}

    def _harmony(self, body, whole) -> dict | None:
        """gpt-oss: the same question with the same seed, but the plain text is read here. None if it holds no whole reply."""
        try:
            _, text, made = self._plain(body)
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError, KeyError):
            return None
        got = harmony.read("<|start|>assistant" + text)
        if got is None:
            return None
        calls = [{"id": f"c{len(whole):04}{n:04}", "name": name, "arguments": json.loads(raw), "raw": raw} for n, (name, raw) in enumerate(got["calls"])]
        return {"content": got["content"], "tool_calls": calls, "prompt_tokens": made.get("tokens_evaluated"), "completion_tokens": made.get("tokens_predicted"), "finish_reason": "tool_calls" if calls else "stop", "reasoning_characters": len(got["reasoning"]), "reasoning": got["reasoning"], "read_by_brb": True}

    def read(self, answer, messages):
        """The reply in the form that the runner uses."""
        choice, usage = answer["choices"][0], answer.get("usage") or {}
        message, calls = choice["message"], []
        thinking = message.get("reasoning_content") or message.get("reasoning") or ""
        proposed, late = message.get("tool_calls") or [], []
        if not proposed and not (message.get("content") or "").strip():
            thinking, late = late_calls.read(thinking)
            proposed = [{"function": {"name": name, "arguments": raw}} for name, raw in late]
        for number, call in enumerate(proposed):
            raw = call["function"].get("arguments") or "{}"
            raw = raw if isinstance(raw, str) else json.dumps(raw)
            try:
                arguments = json.loads(raw)
            except json.JSONDecodeError:
                arguments, raw = None, "{}"  # the tool answers with an error and the attempt is recorded
            # own identifiers: unique in the episode, equal in repeats, and 9 characters as Mistral's template demands
            calls.append({"id": f"c{len(messages):04}{number:04}", "name": call["function"]["name"], "arguments": arguments, "raw": raw})
        return {"content": message.get("content") or "", "tool_calls": calls, "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                "finish_reason": "tool_calls" if late else choice.get("finish_reason"), "reasoning_characters": len(thinking), "reasoning": thinking, **({"read_by_brb": True} if late else {})}

