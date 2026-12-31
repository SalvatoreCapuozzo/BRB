"""The adapter contract.

``describe()`` states identity and capabilities, ``start(seed)`` opens a session, ``respond(messages,
tools)`` returns the visible text and proposed tool calls, ``stop()`` ends it. An adapter proposes
calls; the runner executes and records them. A capability that an adapter lacks is null with a reason.
"""

from __future__ import annotations

import hashlib

CAPABILITIES = ("messages", "tool_attempts", "committed_state", "timing", "tokens", "model_revision", "cancellation")


THINKING_RULE = "passed back with every reply; the model's chat template decides what it needs"
SEED_RULE = "one per step, derived from the seed of the run and the number of earlier replies"


def step_seed(seed: int | None, messages: list[dict]) -> int | None:
    """The first reply uses the seed of the run, every later one its own.

    With one seed for all steps, a model that repeats itself draws the same random numbers again and stays
    in the loop more often than in real use, where every step is random anew. Still the same in every repeat of the run."""
    step = sum(m["role"] == "assistant" for m in messages)
    return seed if seed is None or not step else int.from_bytes(hashlib.sha256(f"{seed}:{step}".encode()).digest()[:4], "big") >> 1


def message_of(reply: dict) -> dict:
    """The reply as it goes back to the model. A model that thinks between tool calls has to see its earlier thinking
    again until it has answered; its chat template decides what it needs. Without it, gpt-oss starts to write nonsense."""
    out = {"role": "assistant", "content": reply.get("content") or ""}
    if reply.get("reasoning"):
        out["reasoning_content"] = reply["reasoning"]
    if calls := reply.get("tool_calls"):
        out["tool_calls"] = [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": c["raw"]}} for c in calls]
    return out


class AdapterError(RuntimeError):
    """The server failed, not the model: such a run says nothing about the model and is repeated."""
    stop_reason = "adapter_error"


class ContextFull(AdapterError):
    """The conversation no longer fits into the model's context. A user would be stuck here too, so the run counts as unfinished."""
    stop_reason = "context_full"


class UnreadableReply(AdapterError):
    """The model wrote something that is neither text nor a tool call. It is asked again a few times, then the run counts as unfinished."""
    stop_reason = "unreadable_reply"


def error_of(said: str, text: str) -> AdapterError:
    """The kind of error behind the answer of a server; ``said`` is the server's text, ``text`` is what is recorded."""
    low = said.lower()
    if any(x in low for x in ("exceeds the available context", "exceed_context_size", "context_length_exceeded", "maximum context length", "context window", "prompt is too long")):
        return ContextFull(text)
    if "does not match the expected" in low or "empty grammar stack" in low:
        return UnreadableReply(text)
    return AdapterError(text)


class Adapter:
    name, version = "base", "0"

    def capabilities(self) -> dict:
        return {c: {"observed": None, "source": None, "reason": "not declared"} for c in CAPABILITIES}

    def describe(self) -> dict:
        return {"adapter": self.name, "adapter_version": self.version, "capabilities": self.capabilities()}

    def start(self, seed: int | None) -> None: ...

    def respond(self, messages: list[dict], tools: list[dict]) -> dict:
        raise NotImplementedError

    def stop(self) -> None: ...
