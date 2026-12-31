"""The BRB app on Streamlit: a page for people (page.py) and one address for the program on the user's computer.

The tests themselves are not in this repository. ``private_side`` loads them when the app starts, if the app has the keys.
"""

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor

import streamlit as st
from starlette.responses import JSONResponse
from starlette.routing import Route

import private_side

MOST = 8_000_000  # bytes in one message
WORKERS = ThreadPoolExecutor(64, thread_name_prefix="brb")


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


private_side.start()
app = st.App("page.py", routes=[Route("/api/brb", brb, methods=["POST"]), Route("/api/brb", hello, methods=["GET"])])
