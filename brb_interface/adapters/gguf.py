"""Reads what a model file in the GGUF format says about itself: architecture, size, context, chat template.

Only the head of the file is read. The file comes from somebody else, so every length is checked.
"""

from __future__ import annotations

import re
import struct
from pathlib import Path

NUMBERS = {0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i", 6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d"}
TEXT, LIST = 8, 9
MOST_TEXT, MOST_ITEMS = 50_000_000, 5_000_000


class _Head:
    def __init__(self, stream):
        self.stream = stream

    def number(self, kind: str):
        size = struct.calcsize(kind)
        data = self.stream.read(size)
        if len(data) != size:
            raise ValueError("the file ends inside its head")
        return struct.unpack(kind, data)[0]

    def text(self) -> str:
        size = self.number("<Q")
        if size > MOST_TEXT:
            raise ValueError("the head of the file is damaged")
        return self.stream.read(size).decode("utf-8", "replace")

    def value(self, kind: int, keep: bool = True):
        if kind in NUMBERS:
            return self.number(NUMBERS[kind])
        if kind == TEXT:
            return self.text()
        if kind != LIST:
            raise ValueError("the head of the file is damaged")
        inner, count = self.number("<I"), self.number("<Q")
        if count > MOST_ITEMS:
            raise ValueError("the head of the file is damaged")
        if inner in NUMBERS:
            self.stream.seek(count * struct.calcsize(NUMBERS[inner]), 1)
        else:
            for _ in range(count):
                self.value(inner)
        return None  # word lists and the like are not needed


def read(path: Path) -> dict:
    """{"metadata", "parameters"}; lists are left out."""
    with open(path, "rb") as stream:
        if stream.read(4) != b"GGUF":
            raise ValueError(f"{Path(path).name} is not a GGUF file")
        head = _Head(stream)
        if head.number("<I") not in (2, 3):
            raise ValueError(f"{Path(path).name} has an unknown version of the GGUF format")
        tensors, pairs = head.number("<Q"), head.number("<Q")
        if tensors > 1_000_000 or pairs > 100_000:
            raise ValueError("the head of the file is damaged")
        metadata = {}
        for _ in range(pairs):
            key = head.text()
            value = head.value(head.number("<I"))
            if value is not None:
                metadata[key] = value
        count = 0
        for _ in range(tensors):
            head.text()
            size = 1
            for _ in range(min(head.number("<I"), 8)):
                size *= head.number("<Q")
            head.number("<I")
            head.number("<Q")
            count += size
    return {"metadata": metadata, "parameters": count}


def bytes_per_token(m: dict) -> int | None:
    """Graphics memory that each token of a conversation takes, from the head of the file. Compared with 13 models here: right, or too much for models that look back only a part of the way."""
    of = lambda key: m.get(f"{m.get('general.architecture')}.{key}")  # noqa: E731
    layers, heads, shared = of("block_count"), of("attention.head_count_kv"), of("attention.key_length_swa") and of("attention.shared_kv_layers") or 0
    width = of("attention.key_length") or (of("embedding_length") or 0) // (of("attention.head_count") or 1)
    if not (layers and heads and width):
        return None  # each layer has its own number
    layers -= shared
    if of("attention.kv_lora_rank"):
        return layers * width * 2
    if every := of("full_attention_interval"):
        layers //= every
    elif of("attention.sliding_window"):
        layers = (layers + 1) // 2
    return layers * heads * (width + (of("attention.value_length") or width)) * 2


def reasoning_of(template: str) -> dict:
    """How the chat template lets reasoning be switched: {"off": options, "on": options}, or nothing if it has no switch."""
    if "enable_thinking" in template:
        return {"off": {"enable_thinking": False}, "on": {"enable_thinking": True}}
    if "reasoning_effort" in template:
        return {"low": {"reasoning_effort": "low"}, "high": {"reasoning_effort": "high"}}
    return {}


def _owner(m: dict) -> str | None:
    """Who made this file: the organization or author named in it, else the account that its address on GitHub or Hugging Face belongs to."""
    for key in ("general.organization", "general.author"):
        if isinstance(m.get(key), str) and m[key].strip():
            return m[key].strip()[:80]
    for key in ("general.repo_url", "general.source.url", "general.url"):
        if isinstance(m.get(key), str) and (found := re.match(r"https?://(?:www\.)?(?:github\.com|huggingface\.co)/([\w.-]+)/[\w.-]+", m[key])):
            return found[1]
    return None


def facts(path: Path) -> dict:
    """The part of it that a report shows. Split files are told apart by their names only, so the size may be that of one part."""
    found = read(path)
    m, arch = found["metadata"], found["metadata"].get("general.architecture")
    experts = m.get(f"{arch}.expert_count") or 0
    return {"architecture": arch, "parameters": round(found["parameters"] / 1e9, 2), "context": m.get(f"{arch}.context_length"), "kind": "mixture of experts" if experts else "dense", "name_in_file": m.get("general.name"), "maker": _owner(m),
            "reasoning": reasoning_of(m.get("tokenizer.chat_template") or "")}
