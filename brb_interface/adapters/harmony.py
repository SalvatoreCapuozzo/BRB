"""Reads a raw reply of gpt-oss in its own format ("harmony") when llama.cpp cannot.

The model sometimes puts a broken header in front of a complete reply, for example ``<|start|>assistant
to=...<|end|>``. llama.cpp then refuses the whole text with an error, although a valid tool call follows. Only
whole, valid parts are taken from the text here; nothing is guessed or completed.
"""

from __future__ import annotations

import json
import re

PART = re.compile(r"(?P<head>(?:(?!<\|start\|>|<\|message\|>|<\|end\|>).)*)<\|message\|>(?P<body>.*?)(?P<end><\|end\|>|<\|call\|>|<\|return\|>|(?=<\|start\|>)|\Z)", re.S)


def read(text: str) -> dict | None:
    """{"content", "reasoning", "calls": [(name, arguments as text)]}, or None if there is nothing whole to take."""
    said, thought, calls = [], [], []
    for part in PART.finditer(text):
        head, body = part["head"], part["body"]
        channel = re.search(r"<\|channel\|>\s*(\w+)", head)
        tool = re.search(r"to=functions\.([A-Za-z_]\w*)", head)
        if tool:
            try:
                json.loads(body)
            except json.JSONDecodeError:
                return None  # cut off or damaged: ask again
            calls.append((tool[1], body.strip()))
        elif channel and channel[1] in ("final", "commentary") and "to=" not in head:
            said.append(body.strip())
        elif channel and channel[1] == "analysis":
            thought.append(body.strip())
    return {"content": "\n\n".join(x for x in said if x), "reasoning": "\n\n".join(thought), "calls": calls} if calls or any(said) else None
