"""How long a test will take on this computer, before it starts. The reference times are those of the leaderboard."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from statistics import median

from .adapters import models
from .core.util import read_json
from .hardware import speed

BOARD = Path(__file__).resolve().parent / "manifests" / "leaderboard.json"
STEP, STEPS = 0.4, 7.5  # seconds that the way to the online test and back takes, and steps in a task
TRY = {"simple": 5, "complex": 2}  # the practice tasks


@lru_cache(maxsize=1)
def board() -> dict:
    return read_json(BOARD) if BOARD.is_file() else {"entries": [], "submitted": [], "tasks": {}, "names": {"parts": {}, "errors": {}}, "jobs": None, "rules": {}, "date": ""}


def tasks(size: str) -> dict[str, int]:
    return board()["tasks"] if size == "full" else TRY


def estimate(model: str, size: str, cpu: bool = False, index: int | None = None, parallel: int = 2) -> dict:
    """{"seconds": about how long, or None, "range": (shortest, longest) of the models in the leaderboard, "basis": why}"""
    count, high = tasks(size), models.reasons(model)
    if models.model(model).get("url"):
        return {"seconds": None, "basis": "the speed of this server is not known"}
    like = [e for e in board()["entries"] if e.get("speed") and e.get("seconds") and (models.level(e["reasoning"]) == "high") == high]
    like = [e for e in like if e["id"] == model] or like
    if not like or not count:
        return {"seconds": None, "basis": "there are no reference times"}
    now, basis = speed(model, cpu, index)
    way = sum(count.values()) * STEPS * STEP / parallel
    slower = 1.0 if parallel > 1 else 1.4  # two chats at a time share the work of the graphics card
    each = [slower * sum(n * e["seconds"][p] / e["parts"][p]["tasks"] for p, n in count.items() if p in e["seconds"]) * e["speed"] / now + way for e in like]
    return {"seconds": median(each), "basis": f"{now:.0f} tokens per second, {basis}", **({"range": (min(each), max(each))} if len(each) > 1 else {})}
