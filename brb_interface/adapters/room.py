"""Keeps a chat inside the context of the model, whatever the size of the model or of its context.

Until the end of 2026 a chat that filled the context ended the task without points. Claude Code, Codex and other
products do not stop there: they take out what is old. So does this, in this order, and only as much as needed:

1. the results of old tool calls, which the model can ask for again;
2. long texts in its own old tool calls, such as files that it wrote;
3. whole old steps;
4. the middle of recent results that are very long, and at last the middle of very long messages.

What the user wrote stays as long as there is anything else to take out. The record of the run always holds the
whole chat; only what the model gets to see is shorter, and the model is told so in the place of each cut.
"""

from __future__ import annotations

import json

GONE = "[This older result was taken out because the chat became too long. Call the tool again if you need it.]"
STEPS = "[{n} earlier steps of the assistant were taken out here because the chat became too long. The files and records show what has been done.]"
MIDDLE = "\n[... {n} characters are left out here because the chat became too long ...]\n"
RECENT = 4  # results that stay whole as long as possible
SMALLEST = 3072  # tokens for the chat, in a context of 4,096. The instructions and tools alone take up to about 1,800
SHORT = 240  # characters: shorter texts are not worth a cut


class TooSmall(ValueError):
    """The context of the model cannot hold even one message with the tools."""


def reserve(context: int, max_tokens: int) -> int:
    """Tokens that stay free for the answer: what it may have at most, but not more than a quarter of the context."""
    return min(max_tokens, context // 4)


def _size(message: dict) -> int:
    return len(message.get("content") or "") + len(message.get("reasoning_content") or message.get("reasoning") or "") + sum(len(c["function"]["arguments"]) + len(c["function"]["name"]) for c in message.get("tool_calls") or ()) + 16


def characters(messages: list[dict], tools=()) -> int:
    return sum(map(_size, messages)) + (len(json.dumps(tools)) if tools else 0)


def middle_out(text: str, most: int) -> str:
    """The start and the end of a long text."""
    if len(text) <= most:
        return text
    kept = max(40, most - len(MIDDLE))
    return text[: kept * 2 // 3] + MIDDLE.format(n=len(text) - kept) + text[-(kept // 3):]


def _shorter_call(call: dict, most: int = SHORT) -> dict:
    """The same call with shorter texts. It stays valid JSON, because chat templates read it."""
    try:
        arguments = json.loads(call["function"]["arguments"])
    except (json.JSONDecodeError, TypeError):
        return call
    if not isinstance(arguments, dict):
        return call
    short = {k: middle_out(v, most) if isinstance(v, str) else v for k, v in arguments.items()}
    return call | {"function": call["function"] | {"arguments": json.dumps(short, ensure_ascii=False)}}


def _without_thoughts(message: dict) -> dict:
    return {k: v for k, v in message.items() if k not in ("reasoning_content", "reasoning")}


class Room:
    """One chat after the other. ``count(messages, tools)`` gives the exact number of tokens; without it, the number is estimated."""

    def __init__(self, context: int, max_tokens: int, count=None):
        self.limit, self.count = context - reserve(context, max_tokens), count
        if self.limit < SMALLEST:
            raise TooSmall(f"a context of {context:,} tokens is too small. BRB needs at least {SMALLEST * 4 // 3:,}, and 32,768 are recommended")
        self.per_token = 2.0  # characters: careful at first, then measured with this model
        self.shortened = 0  # chats that had to be shortened since the last call of ``taken``
        self._forget()

    def _forget(self):
        self.results, self.calls, self.steps, self.most, self.seen, self.first = 0, 0, 0, None, 0, None

    def taken(self) -> int:
        """How many chats were shortened since the last time that somebody asked."""
        n, self.shortened = self.shortened, 0
        return n

    def smaller(self) -> bool:
        """The server refused a chat that should have fitted. From now on every chat gets half the room. False if there is nothing left to give."""
        if self.limit <= SMALLEST // 2:
            return False
        self.limit = max(SMALLEST // 2, self.limit // 2)
        return True

    def learn(self, sent: list[dict], tools, tokens: int | None) -> None:
        """After an answer: how many characters this model gets into a token."""
        if tokens and tokens > 500:
            self.per_token = max(1.0, min(6.0, 0.95 * characters(sent, tools) / tokens))

    def tokens(self, messages, tools) -> int:
        guess = int(characters(messages, tools) / self.per_token)
        if self.count is None or guess < self.limit // 2:
            return guess
        return self.count(messages, tools)

    def _made(self, messages: list[dict]) -> list[dict]:
        """The chat with everything taken out that was decided so far. The decisions stay, so that the model sees the same start at each step."""
        out, results, calls = [], self.results, self.calls
        gone = self._old_steps(messages)[: self.steps]
        dropped, told = {i for step in gone for i in step}, {}
        for step in gone:
            before = max((i for i in range(step[0]) if messages[i]["role"] == "user"), default=0)
            told[before] = told.get(before, 0) + 1
        for i, m in enumerate(messages):
            tool = m["role"] == "tool"
            old_result, old_call = tool and results > 0, bool(m.get("tool_calls")) and calls > 0
            results, calls = results - tool, calls - bool(m.get("tool_calls"))
            if i in dropped:
                continue
            m = dict(m)
            if old_result and len(m.get("content") or "") > SHORT:
                m["content"] = GONE
            if old_call:
                m = _without_thoughts(m) | {"tool_calls": [_shorter_call(c) for c in m["tool_calls"]]}
            if self.most:
                m["content"] = middle_out(m.get("content") or "", self.most)
                if m.get("tool_calls"):
                    m = _without_thoughts(m) | {"tool_calls": [_shorter_call(c, self.most) for c in m["tool_calls"]]}
            if i in told:
                m["content"] = f"{m.get('content') or ''}\n\n{STEPS.format(n=told[i])}"
            out.append(m)
        return out

    @staticmethod
    def _old_steps(messages) -> list[list[int]]:
        """Each step: a message of the assistant with calls, and the results that belong to it. The last one always stays."""
        steps: list[list[int]] = []
        for i, m in enumerate(messages):
            if m["role"] == "assistant" and m.get("tool_calls"):
                steps.append([i])
            elif m["role"] == "tool" and steps:
                steps[-1].append(i)
        return steps[:-1]

    def fit(self, messages: list[dict], tools=(), harder: bool = False) -> list[dict]:
        """The chat as the model gets it. ``harder``: the answer did not fit behind it, so take out more."""
        first = messages[1].get("content") if len(messages) > 1 else None
        if len(messages) < self.seen or first != self.first:
            self._forget()  # another chat
        fresh = not (self.results or self.calls or self.steps or self.most)
        self.seen, self.first = len(messages), first
        out = self._made(messages)
        if not harder and self.tokens(out, tools) <= self.limit:
            return out
        goal = self.limit * (4 if harder else 6) // 10  # a good deal less, so that not every step takes something out
        tools_there, calls_there = sum(m["role"] == "tool" for m in messages), sum(bool(m.get("tool_calls")) for m in messages)
        ways = [("results", tools_there - RECENT), ("calls", calls_there - RECENT), ("steps", max(0, len(self._old_steps(messages)) - RECENT)), ("results", tools_there - 1), ("calls", calls_there - 1), ("steps", len(self._old_steps(messages)))]
        self.shortened += fresh
        for name, most in ways:
            while getattr(self, name) < most:
                setattr(self, name, min(most, getattr(self, name) + max(1, most // 8)))
                out = self._made(messages)
                if self.tokens(out, tools) <= goal:
                    return out
            if self.tokens(out, tools) <= self.limit and not harder:
                return out
        self.most = self.most or max(4 * SHORT, max(map(_size, messages)))
        while self.tokens(out, tools) > goal and self.most > SHORT:
            self.most = max(SHORT, self.most // 2)
            out = self._made(messages)
        if self.tokens(out, tools) > self.limit:
            raise TooSmall("the instructions and tools alone do not fit into the context of this model")
        return out
