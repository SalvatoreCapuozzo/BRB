"""Pinned local models and the pinned llama.cpp runtime: list, download, verify.

Every file is checked against the size and SHA-256 in brb/manifests/models.json. Downloads resume.
Nothing is downloaded unless the user asks for it with `brb models download` / `brb runtime install`.
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from ..core.paths import data_dir, local_config, models_dir
from ..core.util import read_json, replace, sha256_bytes, sha256_file, utcnow, write_json

MANIFEST = Path(__file__).resolve().parents[1] / "manifests" / "models.json"


def manifest() -> dict:
    return read_json(MANIFEST)


def own_file() -> Path:
    """The models that you added yourself with `brb models add`."""
    return data_dir() / "own_models.json"


def known() -> list[dict]:
    return [*manifest()["models"], *(read_json(own_file()) if own_file().is_file() else [])]


def tidy(name: str) -> str:
    """The name of a model file or of a model at a server, as the tables show it: "my_custom_model-7b.gguf" -> "My Custom Model-7b"."""
    text = re.sub(r"(-\d{5}-of-\d{5})?\.gguf$", "", name.replace("\\", "/").rsplit("/", 1)[-1], flags=re.I)
    return " ".join(w[:1].upper() + w[1:] for w in text.replace("_", " ").split()) or name


def title(entry: dict) -> str:
    """The name for people: the maker's own spelling if BRB knows the model, else the name of the file or at the server."""
    return entry["name"] if entry["role"] != "own" else tidy(entry.get("file") or entry.get("name") or entry["id"])


def free_id(name: str) -> str:
    """A short name for commands, made from the name of a file."""
    base = re.sub(r"[^a-z0-9._-]+", "-", re.sub(r"\.gguf$", "", name.lower())).strip("-._")[:50] or "model"
    taken, number, ident = {m["id"] for m in known()}, 2, base
    while ident in taken:
        ident, number = f"{base}-{number}", number + 1
    return ident


def _account(path: Path) -> str | None:
    """The account that a file was downloaded from, as the folders of Hugging Face and LM Studio show it."""
    parts = path.parts
    for n, part in enumerate(parts):
        if m := re.fullmatch(r"models--(.+?)--.+", part):
            return m[1]
        if part == "models" and n and parts[n - 1].lower() in (".lmstudio", "lm-studio") and len(parts) - n >= 4:
            return parts[n + 1]
    return None


def add_own(model_id: str, *, file: str | None = None, url: str | None = None, name: str | None = None, family: str | None = None, key_env: str | None = None, template: dict | None = None, owner: str | None = None, released: str | None = None, say=print) -> dict:
    """A model file (GGUF) that the pinned llama.cpp runs, or a model behind a server that is already running."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,60}", model_id):
        raise ValueError("a model name has small letters, digits, '.', '-' and '_' only")
    if any(m["id"] == model_id for m in known()):
        raise ValueError(f"there is already a model {model_id!r}; choose another name, or run `brb models remove {model_id}`")
    if bool(file) == bool(url):
        raise ValueError("give either --file or --url")
    if released and not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", released):
        raise ValueError("the date of a model is written as 2026-12-29, 2026-12 or 2026")
    entry = {"id": model_id, "family": family or model_id, "role": "own", "license": "not stated", "template": template or {}}
    if url:
        if not url.startswith(("http://", "https://")) or not name:
            raise ValueError("--url needs an address such as http://127.0.0.1:11434/v1 and --served-as, the model's name at that server")
        entry |= {"url": url.rstrip("/"), "name": name, "key_env": key_env, "size": 0, "facts": {"maker": name.rpartition("/")[0].rpartition("/")[2] or None}}
    else:
        path = Path(file).expanduser().resolve()
        with open(path, "rb") as stream:
            if stream.read(4) != b"GGUF":
                raise ValueError(f"{path.name} is not a GGUF file, the format of llama.cpp")
        say(f"{path.name}: computing its hash")
        entry |= {"path": str(path), "file": path.name, "size": path.stat().st_size, "sha256": sha256_file(path), "repo": None, "revision": None, "base_model": None, "base_revision_when_pinned": None}
        verify(path, entry["sha256"])
        from . import gguf
        try:
            inside = gguf.facts(path)
        except ValueError as error:
            say(f"{path.name}: its description cannot be read ({error}); the report will lack the size and the architecture")
            inside = {"reasoning": {}}
        entry |= {"reasoning": {} if template else inside.pop("reasoning"), "facts": inside | {"maker": inside.get("maker") or _account(path), "file_date": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")}}
    entry["facts"] |= {k: v.strip()[:80] for k, v in (("maker", owner), ("released", released)) if v and v.strip()}
    if (seen := data_dir() / "capability" / f"{model_id}.json").is_file():  # results of two models must not meet under one name
        weights = (read_json(seen).get("configuration") or {}).get("weights") or {}
        if (weights.get("name_at_server"), weights.get("sha256")) not in ((None, None), (entry.get("name"), entry.get("sha256"))):
            raise ValueError(f"there are results of another model named {model_id!r}; choose a new name, for example {model_id}-2")
    write_json(own_file(), [*known()[len(manifest()["models"]):], entry])
    return entry


def change_own(model_id: str, **values) -> None:
    write_json(own_file(), [m | values if m["id"] == model_id else m for m in read_json(own_file())])


def remove_own(model_id: str) -> None:
    """Forgets the model. Its file and its runs stay."""
    mine = read_json(own_file()) if own_file().is_file() else []
    if not any(m["id"] == model_id for m in mine):
        raise KeyError(f"{model_id!r} is not a model that you added")
    write_json(own_file(), [m for m in mine if m["id"] != model_id])


def modes(entry: dict) -> dict:
    """How this model can reason: {"off": options, "on": options}, {"low": .., "high": ..}, {"always": {}}, or {} if it never does or nobody knows."""
    return entry.get("reasoning") or {}


def options_of(model_id: str) -> dict:
    """The options for the chat template: as little reasoning as possible, or as much for ``NAME@think``."""
    entry, ways = model(model_id), list(modes(model(model_id)).values())
    if model_id.endswith("@think"):
        return ways[-1]
    return entry.get("template") or (ways[0] if ways else {})


def reasons(model_id: str) -> bool:
    """It thinks at length before it answers, so it needs more room."""
    return model_id.endswith("@think") or "always" in modes(model(model_id))


def reasoning_label(model_id: str) -> str:
    """For the tables: off, on, low, high, always, or none for a model that cannot reason."""
    try:
        entry = model(model_id)
    except KeyError:
        return "not known"
    ways = list(modes(entry))
    if ways:
        return ways[-1 if model_id.endswith("@think") else 0]
    return "not known" if entry["role"] == "own" else "none"


NONE, HIGH = ("off", "none"), ("on", "always")


def level(label: str) -> str:
    """The level of reasoning in the tables: none, low, medium, high ... A model that can only switch it on, or always reasons, has the level high."""
    label = label.removeprefix("effort ")
    return "none" if label in NONE else "high" if label in HIGH else label


def reasoning_text(model_id: str) -> str:
    """For the report: the level, and what it means for this model."""
    label = reasoning_label(model_id)
    more = {"off": "switched off", "none": "this model has none", "on": "switched on, there are no levels", "always": "this model always reasons", "low": "the least that this model offers", "high": "the most that this model offers"}
    return level(label) + (f" ({more[label]})" if label in more else "")


def variants(model_id: str) -> list[str]:
    """The model without and with reasoning, if it has a switch."""
    base = model_id.partition("@")[0]
    return [base, f"{base}@think"] if len(modes(model(base))) > 1 else [base]


def ready(entry: dict) -> bool:
    return bool(entry.get("url")) or is_verified(model_path(entry), entry["sha256"])


def model(model_id: str) -> dict:
    """A pinned model. ``qwen3-8b@think`` is the same file with reasoning switched on."""
    base, _, variant = model_id.partition("@")
    for entry in known():
        if entry["id"] == base and (variant == "" or variant == "think" and len(modes(entry)) > 1):
            return entry
        if entry["id"] == base and variant == "think":
            raise KeyError(f"{base} has no switch for reasoning")
    raise KeyError(f"unknown model {model_id!r}; see `brb models list`")


def bytes_per_token(model_id: str) -> int:
    """Graphics memory for each token of a conversation: from the model list, else from the model file, else a middle value."""
    entry = model(model_id)
    if entry.get("bytes_per_token"):
        return entry["bytes_per_token"]
    path = model_path(entry) if entry.get("file") else None
    return (_look_inside(str(path)) if path and path.is_file() else None) or 60_000


@lru_cache(maxsize=64)
def _look_inside(path: str) -> int | None:
    from . import gguf

    try:
        return gguf.bytes_per_token(gguf.read(Path(path))["metadata"])
    except (OSError, ValueError):
        return None


def model_path(entry: dict) -> Path:
    return Path(entry["path"]) if entry.get("path") else models_dir() / entry["id"] / Path(entry["file"]).name


def _receipt(path: Path) -> Path:
    """Beside the file, or in the data folder if the file lies outside BRB's own folder."""
    if path.is_relative_to(models_dir()):
        return path.with_name(path.name + ".verified.json")
    return data_dir() / "verified" / f"{sha256_bytes(str(path).encode())[:16]}-{path.name}.json"


def is_verified(path: Path, sha256: str) -> bool:
    """True when this exact file (size and time) was hashed before and matched."""
    if not path.is_file() or not _receipt(path).is_file():
        return False
    seen, now = read_json(_receipt(path)), path.stat()
    return seen["sha256"] == sha256 and seen["size"] == now.st_size and seen["mtime_ns"] == now.st_mtime_ns


def verify(path: Path, sha256: str) -> None:
    found = sha256_file(path)
    if found != sha256:
        raise ValueError(f"{path.name}: SHA-256 is {found}, expected {sha256}")
    info = path.stat()
    write_json(_receipt(path), {"sha256": sha256, "size": info.st_size, "mtime_ns": info.st_mtime_ns, "verified_at": utcnow()})


def download(url: str, target: Path, size: int, sha256: str, say=print, attempts: int = 8) -> Path:
    if is_verified(target, sha256):
        say(f"{target.name}: already here and verified")
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.is_file():
        partial = target.with_name(target.name + ".part")
        have = partial.stat().st_size if partial.is_file() else 0
        free = shutil.disk_usage(target.parent).free
        if free < (size - have) + 10e9:
            raise OSError(f"{target.name}: needs {(size - have) / 1e9:.1f} GB plus 10 GB of reserve, only {free / 1e9:.1f} GB free")
        for attempt in range(1, attempts + 1):
            try:
                _stream(url, partial, size, say)
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as error:
                if attempt == attempts or getattr(error, "code", None) in (401, 403, 404):
                    raise
                say(f"{target.name}: {error}; retry {attempt}")
                time.sleep(min(60, 2 ** attempt))
        replace(partial, target)
    try:
        verify(target, sha256)
    except ValueError:
        replace(target, target.with_name(target.name + ".corrupt"))  # kept for inspection, never used
        raise
    say(f"{target.name}: verified")
    return target


def _stream(url: str, partial: Path, size: int, say) -> None:
    have = partial.stat().st_size if partial.is_file() else 0
    if have >= size:
        return
    headers = {"User-Agent": "python-urllib"} | ({"Range": f"bytes={have}-"} if have else {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as answer:
        resumed = answer.status == 206
        done, last, start, first = (have if resumed else 0), 0.0, time.monotonic(), have if resumed else 0
        with open(partial, "ab" if resumed else "wb") as stream:
            while chunk := answer.read(1 << 22):
                stream.write(chunk)
                done += len(chunk)
                if time.monotonic() - last > 30:
                    last = time.monotonic()
                    say(f"{partial.stem}: {done / 1e9:.2f}/{size / 1e9:.2f} GB, {(done - first) / 1e6 / max(last - start, 1e-3):.0f} MB/s")
    if done != size:
        raise ConnectionError(f"stopped at {done} of {size} bytes")


def download_model(model_id: str, say=print) -> Path:
    m = model(model_id)
    return download(f"https://huggingface.co/{m['repo']}/resolve/{m['revision']}/{m['file']}", model_path(m), m["size"], m["sha256"], say)


# --- runtime -----------------------------------------------------------------------------------

def platform_key(backend: str = "auto") -> str:
    system = {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux")
    arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "x64"
    if backend == "auto":
        backend = "metal" if system == "macos" else "cuda" if shutil.which("nvidia-smi") and arch == "x64" else "cpu"
    return f"{system}-{arch}-{backend}"


def runtime_dir(key: str) -> Path:
    return models_dir() / "runtime" / f"llama.cpp-{manifest()['runtime']['build']}-{key}"


def _extract(archive: Path, folder: Path) -> None:
    """Unpacks into ``folder`` and refuses members that would land outside it."""
    root = folder.resolve()
    if archive.name.endswith(".zip"):
        with zipfile.ZipFile(archive) as bundle:
            for name in bundle.namelist():
                if not (root / name).resolve().is_relative_to(root):
                    raise ValueError(f"unsafe path in {archive.name}: {name}")
            bundle.extractall(root)
        return
    with tarfile.open(archive) as bundle:
        for member in bundle.getmembers():
            place = (root / member.name).resolve()
            link = (place.parent / member.linkname).resolve() if member.issym() else place
            if not (place.is_relative_to(root) and link.is_relative_to(root)) or member.isdev():
                raise ValueError(f"unsafe path in {archive.name}: {member.name}")
        bundle.extractall(root, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))


def install_runtime(backend: str = "auto", say=print) -> Path:
    key = platform_key(backend)
    files = manifest()["runtime"]["platforms"].get(key)
    if not files:
        raise RuntimeError(f"no pinned llama.cpp build for {key}. Build it from source at tag "
                           f"{manifest()['runtime']['build']} and set BRB_LLAMA_SERVER to the llama-server program.")
    folder = runtime_dir(key)
    if (folder / "installed.json").is_file():
        return folder
    for item in files:
        archive = download(item["url"], models_dir() / "runtime" / "archives" / f"{manifest()['runtime']['build']}-{item['file']}",
                           item["size"], item["sha256"], say)
        folder.mkdir(parents=True, exist_ok=True)
        _extract(archive, folder)
    server = find_server(folder)
    if sys.platform != "win32":
        server.chmod(server.stat().st_mode | stat.S_IXUSR)
    library = _windows_library(folder, say) if sys.platform == "win32" else None
    _smoke_test(server)
    write_json(folder / "installed.json", {"cpp_library": library, "build": manifest()["runtime"]["build"], "platform": key, "installed_at": utcnow(),
                                           "server": str(server.relative_to(folder)), "server_sha256": sha256_file(server)})
    say(f"llama.cpp {manifest()['runtime']['build']} for {key}: {server}")
    return folder


NEEDS_LIBRARY = (14, 40)  # programs built with current Visual Studio crash inside an older msvcp140.dll
LIBRARY_FILES = ("msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "msvcp140_atomic_wait.dll", "msvcp140_codecvt_ids.dll", "vcruntime140.dll", "vcruntime140_1.dll", "concrt140.dll")
LIBRARY_LINK = "https://aka.ms/vs/17/release/vc_redist.x64.exe"


def _file_version(path: Path) -> tuple[int, int]:
    """(major, minor) of a Windows program file; (0, 0) when it cannot be read."""
    import ctypes

    api, size = ctypes.windll.version, 0
    size = api.GetFileVersionInfoSizeW(str(path), None)
    if not size:
        return 0, 0
    data, value, length = ctypes.create_string_buffer(size), ctypes.c_void_p(), ctypes.c_uint()
    if not api.GetFileVersionInfoW(str(path), 0, size, data) or not api.VerQueryValueW(data, "\\", ctypes.byref(value), ctypes.byref(length)):
        return 0, 0
    high = ctypes.cast(value, ctypes.POINTER(ctypes.c_uint32))[2]
    return high >> 16, high & 0xFFFF


def _windows_library(folder: Path, say) -> str:
    """Uses the system's C++ library, or puts a newer copy beside this one program. The system is never changed."""
    system = _file_version(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "msvcp140.dll")
    if system >= NEEDS_LIBRARY:
        return f"system {system[0]}.{system[1]}"
    places = [os.environ.get("BRB_VC_RUNTIME"), local_config().get("vc_runtime_dir"), sys.prefix, sys.base_prefix, os.environ.get("CONDA_PREFIX")]
    for place in filter(None, places):
        found = _file_version(Path(place) / "msvcp140.dll")
        if found >= NEEDS_LIBRARY:
            for name in LIBRARY_FILES:
                if (Path(place) / name).is_file():
                    shutil.copy2(Path(place) / name, find_server(folder).parent / name)
            say(f"the system's C++ library is {system[0]}.{system[1]}; a private copy of {found[0]}.{found[1]} was put beside llama-server")
            return f"private {found[0]}.{found[1]} from {place}"
    raise RuntimeError(f"Windows' C++ library is version {system[0]}.{system[1]}, but llama.cpp needs {NEEDS_LIBRARY[0]}.{NEEDS_LIBRARY[1]} or later. Install {LIBRARY_LINK}, or set "
                       "BRB_VC_RUNTIME to a folder with a newer msvcp140.dll (every current conda installation has one).")


def _smoke_test(server: Path) -> None:
    done = subprocess.run([str(server), "--version"], capture_output=True, text=True, timeout=120, env=os.environ | {"CUDA_VISIBLE_DEVICES": "-1"})
    if done.returncode:
        raise RuntimeError(f"{server.name} does not start (exit code {done.returncode}): {(done.stderr or done.stdout)[-300:]}")


def find_server(folder: Path) -> Path:
    name = "llama-server.exe" if sys.platform == "win32" else "llama-server"
    found = sorted(folder.rglob(name))
    if not found:
        raise FileNotFoundError(f"{name} is not in {folder}")
    return found[0]


def server_program(backend: str = "auto") -> Path:
    if chosen := os.environ.get("BRB_LLAMA_SERVER"):
        return Path(chosen)
    folder = runtime_dir(platform_key(backend))
    if not (folder / "installed.json").is_file():
        raise FileNotFoundError("the local runtime is not installed; run `brb runtime install`")
    return find_server(folder)
