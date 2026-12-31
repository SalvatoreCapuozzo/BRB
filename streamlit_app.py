"""The BRB app on Streamlit: a page for people (page.py), and the way between this page and the tests.

BRB itself runs here. The page in the browser carries every question to the model on the user's computer. The tests are
not in this repository: ``private_side`` loads them when the app starts, if the app has the keys.
"""

import asyncio
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

import private_side

ROOT = Path(__file__).resolve().parent
MOST = 8_000_000  # bytes in one message
WORKERS = ThreadPoolExecutor(64, thread_name_prefix="brb")
SETUP = {"windows.cmd": "brb-setup.cmd", "unix.sh": ""}  # the name of the file on the user's computer
HOME = json.loads((ROOT / "address.json").read_text(encoding="utf-8"))["app"].rstrip("/")


async def brb(request):
    """One JSON message in, one out. The answer always has the number 200, because Streamlit's cloud changes the others."""
    data = b""
    async for part in request.stream():
        data += part
        if len(data) > MOST:
            return JSONResponse({"ok": False, "error": "the message is too long"})
    try:
        body = json.loads(data)
    except (ValueError, RecursionError):
        return JSONResponse({"ok": False, "error": "a message is a JSON object"})
    return JSONResponse(await asyncio.get_running_loop().run_in_executor(WORKERS, private_side.handle, body))


async def hello(_request):
    """For a quick look whether the app is awake."""
    return JSONResponse(await asyncio.get_running_loop().run_in_executor(WORKERS, private_side.handle, {"do": "hello"}))


def page_of(host: str) -> str:
    """The address that Ollama has to allow: that of the published app, or of an app on this computer."""
    return f"http://{host}" if re.fullmatch(r"(localhost|127\.0\.0\.1):\d{1,5}", host) else HOME


async def setup(request):
    """The file that prepares Ollama, with the address of this page in it."""
    name = request.path_params["name"]
    if name not in SETUP:
        return JSONResponse({"ok": False, "error": "there is no such file"})
    data = (ROOT / "setup" / name).read_bytes().replace(b"__PAGE__", page_of(request.headers.get("host", "")).encode())
    return Response(data, media_type="application/octet-stream" if SETUP[name] else "text/plain", headers={"Content-Disposition": f'attachment; filename="{SETUP[name]}"'} if SETUP[name] else {})


private_side.start()
app = st.App("page.py", routes=[Route("/api/brb", brb, methods=["POST"]), Route("/api/brb", hello, methods=["GET"]), Route("/setup/{name}", setup, methods=["GET"])])
