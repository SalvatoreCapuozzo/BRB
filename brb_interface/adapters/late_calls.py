"""Finds a tool call that the model server filed under "reasoning".

Qwen3 writes ``<tool_call>{...}</tool_call>``. If it does so at once, without thinking first, llama.cpp sometimes
returns the whole call as reasoning and the reply looks empty (seen in 7 of 59 replies of Qwen3 8B with reasoning).
Only whole, valid calls at the very end of a reply that holds nothing else are taken; nothing is guessed or completed.
"""

from __future__ import annotations

import json
import re

TAIL = re.compile(r"(?:<tool_call>\s*\{(?:(?!</?tool_call>).)*\}\s*</tool_call>\s*)+\Z", re.S)
ONE = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def read(thinking: str) -> tuple[str, list[tuple[str, str]]]:
    """(the reasoning without the calls, [(name, arguments as text)])"""
    tail = TAIL.search(thinking)
    if tail is None:
        return thinking, []
    calls = []
    for text in ONE.findall(tail[0]):
        try:
            call = json.loads(text)
            calls.append((call["name"], json.dumps(call.get("arguments") or {}, ensure_ascii=False)))
        except (json.JSONDecodeError, KeyError, TypeError):
            return thinking, []
    return thinking[:tail.start()].rstrip(), calls
