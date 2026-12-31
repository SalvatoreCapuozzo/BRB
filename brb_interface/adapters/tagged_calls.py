"""Reads a plain reply of a Qwen3 model: reasoning, text and ``<tool_call>{"name": ..., "arguments": {...}}</tool_call>``.

llama.cpp constrains a reply as soon as a tool call begins: after it, only another call or the end is possible. Qwen3 4B
2507 Thinking likes to add a sentence after its calls. As that is not possible, it writes the same calls again and again
until its limit is reached (4 of its first 10 runs, with 506 to 813 calls in one reply). Without the constraint it writes
its calls, its sentence, and stops. So BRB asks for the plain text of this model and reads the calls itself, as other
model servers do.
"""

from __future__ import annotations

import json
import re

CALL = re.compile(r"<tool_call>\s*(.*?)\s*(?:</tool_call>|\Z)", re.S)
END = re.compile(r"(?:<\|im_end\|>|<\|endoftext\|>)\s*\Z")


def read(text: str, thinking: bool) -> dict | None:
    """{"content", "reasoning", "calls": [(name, arguments as text)]}, or None if a call has no readable name.

    ``thinking``: the prompt has already opened the reasoning, so the reply begins inside it.
    """
    text, thought = END.sub("", text), ""
    if thinking or text.lstrip().startswith("<think>"):
        thought, closed, text = text.partition("</think>")
        thought = thought.replace("<think>", "", 1).strip()
        if not closed:  # cut off while reasoning
            return {"content": "", "reasoning": thought, "calls": []}
    calls = []
    for part in CALL.findall(text):
        try:
            call = json.loads(part)
            calls.append((call["name"], json.dumps(call.get("arguments") or {}, ensure_ascii=False)))
        except (json.JSONDecodeError, KeyError, TypeError):
            name = re.search(r'"name"\s*:\s*"(\w+)"', part)
            if not name:
                return None
            calls.append((name[1], part))  # damaged arguments: the tool answers with an error, as for every other model
    return {"content": re.sub(r"\n{3,}", "\n\n", CALL.sub("", text)).strip(), "reasoning": thought, "calls": calls}


def repeats(calls: list[dict]) -> bool:
    """Whether a reply holds the same call three times or more. No other model of the leaderboard ever did this."""
    seen = [json.dumps(c.get("function"), sort_keys=True) for c in calls]
    return any(seen.count(x) >= 3 for x in set(seen))
