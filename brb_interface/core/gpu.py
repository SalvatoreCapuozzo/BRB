"""A guard for shared computers: use a GPU only while nobody else computes on it.

Nothing here stops or changes another program. If someone else starts on our GPU, we leave it
between two episodes and wait. Without nvidia-smi (macOS, CPU only) there is nothing to guard.

Some programs do not start at all while their GPU is taken: they wait, and nvidia-smi does not show them.
brb.local.json can name them, for example {"yield_to": {"0": ["OtherProject"]}}: as long as a program
with this text in its path is running, GPU 0 counts as taken.

The owner of a program can also allow us to compute beside it: {"share_with": ["OtherProject"]}. Then a model is
loaded only if SPARE stays free next to it, and the card is cleared as soon as less than LEAVE is free, so that the
other program never runs out of memory because of us.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time

from .paths import local_config

DESKTOP = ("c:\\windows\\", "\\windowsapps\\", "\\edgewebview\\", "\\microsoft vs code\\", "\\google\\chrome\\", "\\microsoft\\edge\\", "\\mozilla firefox\\", "\\microsoft office\\",
           "/usr/lib/xorg/", "/usr/bin/gnome-shell", "/usr/bin/xwayland", "/usr/bin/plasmashell", "/usr/bin/kwin", "/usr/lib/firefox", "/opt/google/chrome")
MAX_TEMPERATURE = 88
SPARE = {"card": 4096, "computer": 16384}  # MiB that must stay free beside our model before it is loaded on a card that we share
WARM = 80  # °C: a shared card that is this warm from the work of others gets no model from us, because more heat would slow them down. At 83 °C BRB pauses anyway
LEAVE = {"card": 2560, "computer": 10240}  # with less than this, we leave a shared card at once; the gap to SPARE lets one more small program start first


def _smi(*query: str) -> list[list[str]]:
    done = subprocess.run(["nvidia-smi", *query, "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=30, errors="replace")
    return [[c.strip() for c in line.split(",")] for line in done.stdout.splitlines() if line.strip()] if done.returncode == 0 else []


def available() -> bool:
    return shutil.which("nvidia-smi") is not None


def gpus() -> list[dict]:
    keys = ("index", "name", "memory.total", "memory.used", "memory.free", "utilization.gpu", "temperature.gpu", "driver_version")
    rows = _smi("--query-gpu=" + ",".join(keys)) if available() else []
    return [{"index": int(r[0]), "name": r[1], "total_mib": int(r[2]), "used_mib": int(r[3]), "free_mib": int(r[4]), "load": int(r[5]) if r[5].isdigit() else None, "temperature": int(r[6]) if r[6].isdigit() else None, "driver": r[7]} for r in rows]


def is_desktop(program: str) -> bool:
    return any(mark in program.lower() for mark in DESKTOP)


def is_brb(program: str) -> bool:
    """A model server that BRB started itself, on this or on the other GPU."""
    place = str(local_config().get("models_dir") or "brb").replace("\\", "/").lower()
    return "llama-server" in program.lower() and place in program.replace("\\", "/").lower()


def programs() -> list[tuple[int, str]]:
    """[(pid, path or command line)] of what runs on this computer, as far as this account may see it."""
    if os.name != "nt":
        done = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=30, errors="replace")
        return [(int(a), b.strip()) for a, _, b in (line.strip().partition(" ") for line in done.stdout.splitlines()) if a.isdigit()]
    import ctypes
    from ctypes import wintypes

    kernel, found = ctypes.WinDLL("kernel32", use_last_error=True), []
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.OpenProcess.argtypes, kernel.CloseHandle.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD), (wintypes.HANDLE,)
    kernel.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
    ids, used = (wintypes.DWORD * 8192)(), wintypes.DWORD()
    kernel.K32EnumProcesses(ctypes.byref(ids), ctypes.sizeof(ids), ctypes.byref(used))
    for pid in ids[: used.value // ctypes.sizeof(wintypes.DWORD)]:
        if handle := kernel.OpenProcess(0x1000, False, pid):  # 0x1000: may only ask for the name
            name, size = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
            if kernel.QueryFullProcessImageNameW(handle, 0, name, ctypes.byref(size)):
                found.append((pid, name.value))
            kernel.CloseHandle(handle)
    return found


def waiting(index: int) -> list[tuple[int, str]]:
    """Programs that have priority on GPU ``index`` (brb.local.json: yield_to), whether they compute already or wait for it."""
    marks = [m.lower() for m in (local_config().get("yield_to") or {}).get(str(index), [])]
    return [(pid, path) for pid, path in programs() if any(m in path.lower() for m in marks)] if marks else []


def _computing(index: int) -> list[tuple[int, str]]:
    rows = _smi("-i", str(index), "--query-compute-apps=pid,process_name")
    return [(int(r[0]), r[1]) for r in rows if len(r) >= 2 and r[0].isdigit() and not is_desktop(r[1])]


def together(add: int | None = None) -> set[int]:
    """Model servers that one scripts/run_all.py has put on one card on purpose: they are no strangers to each other. ``add``: this one, too."""
    path = os.environ.get("BRB_TOGETHER")  # a file with one process number in each line
    if not path:
        return set()
    if add is not None:
        with open(path, "a", encoding="utf-8") as stream:
            stream.write(f"{add}\n")
    try:
        with open(path, encoding="utf-8") as stream:
            return {int(line) for line in stream if line.strip().isdigit()}
    except OSError:
        return set()


def others(index: int, own: set[int] = frozenset()) -> list[tuple[int, str]]:
    """Programs computing on GPU ``index`` that are neither ours nor drawing the desktop."""
    ours = own | together()
    return [x for x in _computing(index) if x[0] not in ours]


def _friendly(program: str) -> bool:
    return any(m.lower() in program.lower() for m in local_config().get("share_with") or [])


def friends(index: int, own: set[int] = frozenset()) -> list[tuple[int, str]]:
    """Programs on GPU ``index`` beside which we may compute (brb.local.json: share_with)."""
    return [x for x in others(index, own) if _friendly(x[1])] if local_config().get("share_with") else []


def spare_memory() -> int | None:
    """MiB that programs on this computer can still ask for. On Windows, the memory of the graphics cards counts, too: when this limit is reached, other programs fail."""
    if os.name == "nt":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), *((n, ctypes.c_ulonglong) for n in ("total", "free", "total_commit", "free_commit", "total_virtual", "free_virtual", "extended"))]

        status = Status(length=ctypes.sizeof(Status))
        return int(status.free_commit / 2**20) if ctypes.WinDLL("kernel32").GlobalMemoryStatusEx(ctypes.byref(status)) else None
    try:
        with open("/proc/meminfo", encoding="utf-8") as stream:
            return next(int(line.split()[1]) // 1024 for line in stream if line.startswith("MemAvailable:"))
    except (OSError, StopIteration):
        return None


def processor_times() -> tuple[float, float] | None:
    """(time without work, all time) of all processor cores since the start of the computer; only differences mean something."""
    if os.name == "nt":
        import ctypes

        idle, kernel, user = ctypes.c_ulonglong(), ctypes.c_ulonglong(), ctypes.c_ulonglong()
        done = ctypes.WinDLL("kernel32").GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
        return (float(idle.value), float(kernel.value + user.value)) if done else None  # the time without work is part of the kernel's
    try:
        with open("/proc/stat", encoding="utf-8") as stream:
            n = [float(x) for x in stream.readline().split()[1:9]]
        return n[3] + n[4], sum(n)
    except (OSError, ValueError, IndexError):
        return None


def tight(index: int, needed_mib: int | None = None) -> str | None:
    """Why a shared GPU has no room for us: before a model with ``needed_mib`` is loaded, or (without a number) while ours is there."""
    limit, needed = (LEAVE, 0) if needed_mib is None else (SPARE, needed_mib)
    info = next((g for g in gpus() if g["index"] == index), {})
    if needed and (info.get("temperature") or 0) >= WARM:
        return f"the card has {info['temperature']} °C, and we start beside others only below {WARM} °C"
    for name, free in (("card", info.get("free_mib")), ("computer", spare_memory())):
        if free is None:
            return f"the free memory of the {name} is unknown"
        if free < needed + limit[name]:
            return f"the {name} has {free} MiB free, and " + (f"{needed} for the model and {limit[name]} for others are needed" if needed else f"{limit[name]} must stay free for others")
    return None


def strangers(index: int, own: set[int] = frozenset()) -> list[tuple[int, str]]:
    """Programs that need GPU ``index`` for themselves, and those that have priority there. Friends count only when memory gets tight."""
    computing = others(index, own)
    if any(_friendly(name) for _, name in computing) and not tight(index):
        computing = [x for x in computing if not _friendly(x[1])]
    return computing + [x for x in waiting(index) if x[0] not in {pid for pid, _ in computing}]


def allowed() -> list[int] | None:
    """GPU numbers this computer's owner permits (brb.local.json: allowed_gpus); None means any."""
    return local_config().get("allowed_gpus")


def problems(index: int, needed_mib: int, own: set[int] = frozenset()) -> list[str]:
    info = next((g for g in gpus() if g["index"] == index), None)
    if info is None:
        return [f"GPU {index} does not exist"]
    out = []
    if (chosen := allowed()) is not None and index not in chosen:
        out.append(f"GPU {index} is not in allowed_gpus")
    if found := strangers(index, own):
        out.append("in use by " + ", ".join(f"{name.replace(chr(92), '/').split('/')[-1]} ({pid})" for pid, name in found))
    if friends(index, own):
        if why := tight(index, needed_mib):
            out.append(f"shared, but {why}")
    elif info["free_mib"] < needed_mib:
        out.append(f"only {info['free_mib']} MiB free, {needed_mib} needed")
    if (info["temperature"] or 0) >= MAX_TEMPERATURE:
        out.append(f"{info['temperature']} °C")
    return out


def _brb_too(index: int) -> bool:
    return any(is_brb(name) for _, name in _computing(index))


def too_hot(index: int, pausing: bool = False) -> str | None:
    """Reason to start no new work: our GPU, or a neighbour that our heat could slow down, is too warm.
    A neighbour on which BRB computes as well does not count: the run there pauses by itself.

    Defaults suit cards with a target of 83 °C; brb.local.json may set pause_temperature and resume_temperature.
    A shared card has the same limits: the other program alone can hold it at 77 °C, and with a lower limit we would hardly ever go on.
    """
    limit, resume = local_config().get("pause_temperature", 83), local_config().get("resume_temperature", 80)
    for info in gpus():
        t, mine = info["temperature"] or 0, info["index"] == index
        if (t >= limit and (mine or not _brb_too(info["index"]))) or (pausing and mine and t > resume):
            return f"GPU {info['index']} has {t} °C"
    return None


def choose(needed_mib: int) -> int:
    """The permitted GPU with the most free memory that nobody else uses."""
    reasons = {}
    for info in sorted(gpus(), key=lambda g: -g["free_mib"]):
        if not (why := problems(info["index"], needed_mib)):
            return info["index"]
        reasons[info["index"]] = why
    raise RuntimeError(f"no GPU may be used now: {reasons}. Use --cpu, or try again later.")


def wait(index: int, needed_mib: int, own: set[int], say=print, poll: float = 60, limit: float = 6 * 3600) -> bool:
    """Blocks while GPU ``index`` is not ours to use. False when ``limit`` seconds have passed."""
    start, told = time.monotonic(), False
    while why := problems(index, needed_mib, own):
        if not told:
            say(f"GPU {index}: {'; '.join(why)}. Waiting.")
            told = True
        if time.monotonic() - start > limit:
            return False
        time.sleep(poll)
    return True
