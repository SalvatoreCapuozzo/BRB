"""What this computer has and how fast it is: memory, graphics cards, and the speed of a model on them.

Everything is only read. The free memory is what counts for a start: a model that does not fit fails or
slows down the whole computer.
"""

from __future__ import annotations

import ctypes
import os
import platform
import re
import subprocess
import sys
from functools import lru_cache
from statistics import median

from .adapters import models
from .core import gpu
from .core.paths import data_dir
from .core.util import read_json

CONTEXT, TOGETHER = 32768, 2  # as in brb bench: two conversations at a time with this much room each
# memory bandwidth in GB/s: the speed of a language model depends mostly on it. The longest name that fits counts.
BANDWIDTH = {"RTX 2060": 336, "RTX 2070": 448, "RTX 2080": 448, "RTX 2080 Ti": 616, "RTX 3050": 224, "RTX 3060": 360, "RTX 3060 Ti": 448, "RTX 3070": 448, "RTX 3070 Ti": 608, "RTX 3080": 760, "RTX 3080 Ti": 912, "RTX 3090": 936, "RTX 3090 Ti": 1008,
             "RTX 4050": 192, "RTX 4060": 272, "RTX 4060 Ti": 288, "RTX 4070": 504, "RTX 4070 Ti": 504, "RTX 4070 Ti SUPER": 672, "RTX 4080": 717, "RTX 4090": 1008, "RTX 5060": 448, "RTX 5070": 672, "RTX 5070 Ti": 896, "RTX 5080": 960, "RTX 5090": 1792,
             "RTX A4000": 448, "RTX A5000": 768, "RTX A6000": 768, "RTX 6000 Ada": 960, "A100": 1555, "H100": 2000, "L4": 300, "Tesla T4": 320, "V100": 900,
             "Apple M1": 68, "Apple M1 Pro": 200, "Apple M1 Max": 400, "Apple M1 Ultra": 800, "Apple M2": 100, "Apple M2 Pro": 200, "Apple M2 Max": 400, "Apple M2 Ultra": 800, "Apple M3": 100, "Apple M3 Pro": 150, "Apple M3 Max": 400, "Apple M3 Ultra": 800, "Apple M4": 120, "Apple M4 Pro": 273, "Apple M4 Max": 546}
PLAIN_GPU, PLAIN_CPU = 300, 50  # for cards that are not in the list, and for a processor


class _Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), *((n, ctypes.c_ulonglong) for n in ("total", "free", "total_page", "free_page", "total_virtual", "free_virtual", "free_extended"))]


def _say(*command: str) -> str:
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=10, errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def ram() -> dict | None:
    """{"total", "free"} in bytes; None if the system does not say."""
    try:
        if sys.platform == "win32":
            m = _Memory(length=ctypes.sizeof(_Memory))
            return {"total": m.total, "free": m.free} if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) else None
        if sys.platform == "darwin":
            page = int(_first(r"page size of (\d+)", text := _say("vm_stat")) or 4096)
            free = sum(int(_first(rf"Pages {k}:\s+(\d+)", text) or 0) for k in ("free", "inactive", "speculative", "purgeable"))
            return {"total": int(_say("sysctl", "-n", "hw.memsize")), "free": free * page}
        with open("/proc/meminfo", encoding="ascii") as stream:
            rows = {k: int(v.split()[0]) * 1024 for k, _, v in (line.partition(":") for line in stream)}
        return {"total": rows["MemTotal"], "free": rows["MemAvailable"]}
    except (OSError, ValueError, KeyError, AttributeError):
        return None


def _first(pattern: str, text: str) -> str:
    return m.group(1) if (m := re.search(pattern, text)) else ""


@lru_cache(maxsize=1)
def processor() -> str:
    name = ""
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                name = winreg.QueryValueEx(key, "ProcessorNameString")[0]
        except OSError:
            pass
    elif sys.platform == "darwin":
        name = _say("sysctl", "-n", "machdep.cpu.brand_string")
    else:
        try:
            with open("/proc/cpuinfo", encoding="utf-8", errors="replace") as stream:
                name = _first(r"model name\s*:\s*(.+)", stream.read())
        except OSError:
            pass
    return " ".join((name or platform.processor() or platform.machine()).split())


def graphics() -> list[dict]:
    """The NVIDIA cards with their state now: {"index", "name", "total_mib", "free_mib", "load", "temperature", "allowed", "busy"}. ``busy``: programs of others that compute on it."""
    if not gpu.available():
        return []
    permitted = gpu.allowed()
    return [{**g, "allowed": permitted is None or g["index"] in permitted, "busy": [name.replace("\\", "/").rsplit("/", 1)[-1] for _, name in gpu.strangers(g["index"]) or gpu.friends(g["index"])]} for g in gpu.gpus()]


def describe() -> dict:
    """For a report: what the numbers were made on. No names of the computer or of its user."""
    memory = ram()
    system = f"{platform.system()} {platform.release()}" if sys.platform != "darwin" else f"macOS {platform.mac_ver()[0]}"
    return {"system": system, "machine": platform.machine(), "processor": processor(), "cores": os.cpu_count(), "ram_gb": round(memory["total"] / 2**30) if memory else None, "python": platform.python_version()}


# --- does it fit? -----------------------------------------------------------------------------------------------------------

def needed_mib(model: str) -> int:
    """Memory that a model needs with the settings of the benchmark, like in adapters/llamacpp.py."""
    from .adapters.llamacpp import memory_needed

    return memory_needed(model, TOGETHER, CONTEXT)


def fits(model: str) -> dict:
    """{"needed_mib", "where": {gpu number or "cpu": problem or ""}}"""
    need, memory = needed_mib(model), ram()
    where: dict = {}
    for g in graphics():
        where[g["index"]] = "not permitted on this computer" if not g["allowed"] else "in use by " + ", ".join(sorted(set(g["busy"]))) if g["busy"] else "" if g["free_mib"] >= need else f"only {g['free_mib'] / 1024:.0f} GB free"
    where["cpu"] = "" if not memory or memory["free"] / 2**20 >= need else f"only {memory['free'] / 2**30:.0f} GB free"
    return {"needed_mib": need, "where": where}


# --- how fast will it be? -----------------------------------------------------------------------------------------------------

def _measured(model: str) -> float | None:
    """Tokens per second of this model in the short test on this computer."""
    path = data_dir() / "capability" / f"{model}.json"
    return ((read_json(path).get("probes") or {}).get("tokens_per_second") if path.is_file() else None) or None


def _per_token(model: str, bandwidth: float) -> float:
    """Seconds for one token: reading the active part of the model from memory, and a little on top."""
    e = models.model(model)
    f, size = e.get("facts") or {}, e.get("size", 5e9) / 1e9
    return 0.0025 + size * (f["active"] / f["parameters"] if f.get("active") and f.get("parameters") else 1) / (bandwidth * 0.85)


def _bandwidth(cpu: bool, index: int | None) -> float:
    if cpu:
        return PLAIN_CPU
    names = [g["name"] for g in graphics() if index in (None, g["index"])][:1] or ([processor()] if sys.platform == "darwin" else [])
    if not names:
        return PLAIN_CPU
    return next((BANDWIDTH[k] for k in sorted(BANDWIDTH, key=len, reverse=True) if k.lower() in names[0].lower()), PLAIN_GPU)


def speed(model: str, cpu: bool = False, index: int | None = None) -> tuple[float, str]:
    """(tokens per second, where the number comes from)"""
    if not cpu and (found := _measured(model)):
        return found, "measured with this model on this computer"
    bandwidth = _bandwidth(cpu, index)
    guess = 1 / _per_token(model, bandwidth)
    if not cpu:  # how this computer does with other models corrects the guess
        ratios = [v * _per_token(p.stem, bandwidth) for p in (data_dir() / "capability").glob("*.json") if any(m["id"] == p.stem.partition("@")[0] and m.get("size") for m in models.known()) and (v := _measured(p.stem))]
        if ratios:
            return guess * median(ratios), "from other models on this computer"
    return guess, "from the memory speed of " + ("the processor" if cpu or bandwidth == PLAIN_CPU else "the graphics card") + ", rough"


def duration(seconds: float | None) -> str:
    """For people, without false precision."""
    if seconds is None:
        return "not known"
    if seconds < 90:
        return "about a minute"
    if seconds < 5400:
        minutes = seconds / 60
        return f"about {round(minutes) if minutes < 15 else 5 * round(minutes / 5)} minutes"
    hours = seconds / 3600
    return f"about {hours:.1f} hours".replace(".0 ", " ") if hours < 10 else f"about {hours:.0f} hours"
