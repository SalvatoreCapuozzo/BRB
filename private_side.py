"""Brings the tests into the app without putting them into this repository.

The maintainer gives the app two keys in Streamlit's settings (see .streamlit/secrets.example.toml). The first one can
only read the private repository with the tasks and the rules. The second one can only write into another private
repository, where the results are kept. Without the keys the page still works, and says that no test can be taken.

Nothing from the private side is ever printed or sent: an error only says that something went wrong.
"""

from __future__ import annotations

import io
import json
import sys
import tarfile
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath

import streamlit as st

API, PACKAGE, MOST = "https://api.github.com", "brb", 300_000_000
CLOSED = "The online test is not connected at the moment. Please try again later."
_lock, _state = threading.Lock(), {"service": None, "why": "starting", "tried": False}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_, **__):
        return None


def _secrets(name: str) -> dict:
    try:
        return dict(st.secrets[name])
    except Exception:  # noqa: BLE001 - there is no file with secrets, or not this part
        return {}


def archive(repository: str, ref: str, key: str, api: str = API) -> bytes:
    """The private repository as a tar file. The key goes to GitHub's interface only, not to the place that it points to."""
    url = f"{api}/repos/{urllib.parse.quote(repository.strip('/'))}/tarball/{urllib.parse.quote(ref)}"
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "brb-app"})
    try:
        with urllib.request.build_opener(_NoRedirect()).open(request, timeout=120) as answer:
            return answer.read(MOST)
    except urllib.error.HTTPError as error:
        place = error.headers.get("Location") or ""
        parts = urllib.parse.urlsplit(place)
        if error.code not in (301, 302, 307, 308) or not (parts.scheme == "https" and (parts.hostname or "").endswith("github.com") or api != API):
            raise RuntimeError(f"GitHub answered {error.code}") from None
    with urllib.request.urlopen(urllib.request.Request(place, headers={"User-Agent": "brb-app"}), timeout=120) as answer:  # noqa: S310 - checked above
        return answer.read(MOST)


def unpack(data: bytes, folder: Path) -> None:
    """Only the program itself, only plain files, and nothing outside ``folder``."""
    with tarfile.open(fileobj=io.BytesIO(data)) as bundle:
        for member in bundle:
            parts = PurePosixPath(member.name).parts[1:]  # without the folder that GitHub puts around everything
            if not member.isfile() or not parts or parts[0] != PACKAGE or ".." in parts:
                continue
            place = folder.joinpath(*parts)
            place.parent.mkdir(parents=True, exist_ok=True)
            place.write_bytes(bundle.extractfile(member).read())


def _load():
    code, inbox = _secrets("private"), _secrets("inbox")
    if not code.get("repository") or not code.get("key"):
        return None, "no keys"
    folder = Path(tempfile.mkdtemp(prefix="brb-"))
    unpack(archive(code["repository"], code.get("ref") or "main", code["key"], code.get("api") or API), folder)
    sys.path.insert(0, str(folder))
    from brb.online import make  # the private part

    return make(folder / "data", inbox or None), "ready"


def _loaded():
    with _lock:
        if not _state["tried"]:
            _state["tried"] = True
            try:
                _state["service"], _state["why"] = _load()
            except Exception as error:  # noqa: BLE001 - the maintainer sees the kind of error in the log, visitors see nothing
                print(f"private side: {type(error).__name__}: {error}"[:300], flush=True)
                _state["why"] = "error"
                threading.Timer(120, _again).start()
        return _state["service"]


def _again() -> None:
    _state["tried"] = False


def start() -> None:
    """In the background, so that the page appears at once."""
    threading.Thread(target=_loaded, daemon=True).start()


def handle(body) -> dict:
    service = _loaded()
    return service.handle(body) if service else {"ok": False, "error": CLOSED, **({"again": 60} if _state["why"] != "no keys" else {})}


def closed() -> bool:
    """True if there is no way to the tests: no keys, or GitHub did not answer."""
    return _state["service"] is None and _state["why"] in ("no keys", "error")


def offer() -> dict | None:
    """For the page: what can be tested now. None while there is no connection."""
    if not _state["service"]:
        return None
    got = json.loads(json.dumps(_state["service"].handle({"do": "hello"})))
    return got if got.get("ok") else None
