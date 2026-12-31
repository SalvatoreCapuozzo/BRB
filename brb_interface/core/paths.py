"""Where BRB keeps data and models, on every platform.

Order for each folder: environment variable, brb.local.json in the working folder, default.
The one-file program has no working folder of its own: it uses the folder in which it lies, or the one
above, if BRB has been used there, and otherwise the folder BRB in the user's home.
"""

from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

from .util import read_json

LOCAL_CONFIG = "brb.local.json"


@lru_cache(maxsize=1)
def _program_home() -> Path:
    here = Path(sys.executable).resolve().parent
    return next((p for p in (Path.cwd(), here, here.parent) if (p / LOCAL_CONFIG).is_file() or (p / "brb_data").is_dir()), Path.home() / "BRB")


def home() -> Path:
    return _program_home() if getattr(sys, "frozen", False) else Path()


def config_file() -> Path:
    return Path(os.environ.get("BRB_CONFIG") or home() / LOCAL_CONFIG)


@lru_cache(maxsize=8)
def _read_config(path: str, changed: int, size: int) -> dict:
    return read_json(Path(path))


def local_config() -> dict:
    """Read again only if the file has changed: the leaderboard asks for it thousands of times."""
    path = config_file()
    try:
        now = path.stat()
    except OSError:
        return {}
    return dict(_read_config(str(path.absolute()), now.st_mtime_ns, now.st_size))


@lru_cache(maxsize=64)
def _resolved(path: str, here: str) -> Path:
    return Path(path).resolve()


def data_dir() -> Path:
    chosen = os.environ.get("BRB_DATA") or local_config().get("data_dir") or "brb_data"
    return _resolved(str(home() / Path(chosen).expanduser()), os.getcwd())


def models_dir() -> Path:
    chosen = os.environ.get("BRB_MODELS") or local_config().get("models_dir")
    return Path(chosen).expanduser().resolve() if chosen else data_dir() / "models"


def tasks_dir() -> Path:
    """Folders in which other products work. Outside the data folder, which holds the expected results."""
    chosen = os.environ.get("BRB_TASKS") or local_config().get("tasks_dir")
    return Path(chosen).expanduser().resolve() if chosen else Path.home() / "agent-tasks"
