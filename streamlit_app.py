"""The BRB app on Streamlit: a page for people (page.py), and the ways to the tests.

    /api/brb            the page
    /connect/CODE/...   the script that the user starts on the computer with the model (folder connect)
    /api/link/CODE/...  this script, when it asks for work
    /api/tools/TOKEN    Claude Code, Codex or Antigravity, when they use a tool of a task (Model Context Protocol)

BRB itself runs here, and the model runs on the user's computer. The tests are not in this repository: ``private_side`` loads
them when the app starts, if the app has the keys.
"""

import asyncio
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st
from starlette.responses import JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

import private_side

ROOT = Path(__file__).resolve().parent
MOST = 8_000_000  # bytes in one message
WORKERS = ThreadPoolExecutor(240, thread_name_prefix="brb")  # most of them only wait: every connected computer and every open page holds one
CONNECT, CODE = ("unix.sh", "windows.ps1", "brb-connect.cmd"), re.compile(r"[A-Za-z0-9_-]{20,60}")
HOME = json.loads((ROOT / "address.json").read_text(encoding="utf-8"))["app"].rstrip("/")


async def body_of(request) -> bytes | None:
    data = b""
    async for part in request.stream():
        data += part
        if len(data) > MOST:
            return None
    return data


async def ask(body) -> dict:
    return await asyncio.get_running_loop().run_in_executor(WORKERS, private_side.handle, body)


async def brb(request):
    """One JSON message in, one out. The answer always has the number 200, because Streamlit's cloud changes the others."""
    data = await body_of(request)
    if data is None:
        return JSONResponse({"ok": False, "error": "the message is too long"})
    try:
        body = json.loads(data)
    except (ValueError, RecursionError):
        return JSONResponse({"ok": False, "error": "a message is a JSON object"})
    if isinstance(body, dict) and body.get("do") in ("script", "tools"):  # they have their own ways
        return JSONResponse({"ok": False, "error": "unknown request"})
    return JSONResponse(await ask(body))


async def link(request):
    """A message of the script: plain text in, plain text out, because a shell cannot read JSON. An empty answer means: ask again later."""
    data, q = await body_of(request), request.query_params
    if data is None:
        data = b'{"error": "the answer is too long"}'
    got = await ask({"do": "script", "code": request.path_params["code"], "what": request.path_params["what"], "number": q.get("number", "0"), "status": q.get("status", ""), "text": data.decode("utf-8", "replace")})
    return PlainTextResponse(got.get("text") or "")


async def tools(request):
    """One message of the Model Context Protocol. A notification gets no answer."""
    data = await body_of(request)
    try:
        message = json.loads(data or b"")
    except (ValueError, RecursionError):
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "this is not JSON"}})
    got = await ask({"do": "tools", "token": request.path_params["token"], "message": message})
    return JSONResponse(got["answer"]) if got.get("answer") else Response()  # always 200: the cloud changes other numbers


async def hello(_request):
    """For a quick look whether the app is awake."""
    return JSONResponse(await ask({"do": "hello"}))


def address(host: str) -> str:
    """Where a program reaches this app. On Streamlit's cloud, everything of an app is under /~/+/."""
    return f"http://{host}" if re.fullmatch(r"(localhost|127\.0\.0\.1):\d{1,5}", host) else f"{HOME}/~/+"


async def connect(request):
    """The script for the user's computer, with the address of this app and the code of the page in it."""
    code, name = request.path_params["code"], request.path_params["name"]
    if name not in CONNECT or not CODE.fullmatch(code):
        return PlainTextResponse("echo 'This line is not complete. Please copy it again from the page of BRB.'\n")
    text = (ROOT / "connect" / name).read_text(encoding="utf-8").replace("__ADDRESS__", address(request.headers.get("host", ""))).replace("__CODE__", code)
    if name.endswith(".cmd"):
        return Response(text.replace("\n", "\r\n"), media_type="application/octet-stream", headers={"Content-Disposition": f'attachment; filename="{name}"'})
    return PlainTextResponse(text)


private_side.start()
app = st.App("page.py", routes=[Route("/api/brb", brb, methods=["POST"]), Route("/api/brb", hello, methods=["GET"]), Route("/connect/{code}/{name}", connect, methods=["GET"]), Route("/api/link/{code}/{what}", link, methods=["POST"]), Route("/api/tools/{token}", tools, methods=["POST"])])
