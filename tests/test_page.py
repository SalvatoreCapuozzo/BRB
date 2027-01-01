"""The page, its data, its scripts and the ways into the app."""
import asyncio
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from starlette.requests import Request  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
data = lambda name: json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))  # noqa: E731


@pytest.fixture(scope="module")
def page():
    from streamlit.testing.v1 import AppTest

    return AppTest.from_file(str(ROOT / "page.py"), default_timeout=60).run()


def test_the_page_opens_without_keys(page):
    assert not page.exception and page.title[0].value == "Behavioral Reliability Benchmark" and len(page.dataframe) >= 3


def test_the_score_is_explained_before_the_table(page):
    order = [x.value for x in page.tabs[0].subheader]
    assert order.index("What the BRB score says") < order.index("Leaderboard") < order.index("Errors of each model")


def test_every_place_is_given_once():
    entries = data("leaderboard")["entries"]
    assert [int(e["place"]) for e in entries] == list(range(1, len(entries) + 1)) and [e["score"] for e in entries] == sorted((e["score"] for e in entries), reverse=True)


def test_the_examples_show_one_clean_task_and_errors(page):
    examples = data("examples")
    assert not examples[0]["found"] and examples[0]["score"][0] == examples[0]["score"][1] and all(e["found"] and e["score"][0] < e["score"][1] for e in examples[1:])
    for e in examples:
        assert not page.segmented_control[0].set_value(e["name"]).run().exception


def test_the_scripts_hold_the_address_of_the_app_and_the_code_of_the_page():
    from streamlit_app import CONNECT, HOME, address, connect

    def get(name, code="c" * 24, host=""):
        return asyncio.run(connect(Request({"type": "http", "method": "GET", "path_params": {"name": name, "code": code}, "headers": [(b"host", host.encode())]}))).body.decode()

    for name in CONNECT:
        for host, where in (("brb.example", f"{HOME}/~/+"), ("localhost:8501", "http://localhost:8501"), ("localhost:1\" & calc", f"{HOME}/~/+")):
            text = get(name, host=host)
            assert where in text and "c" * 24 in text and "__ADDRESS__" not in text and "__CODE__" not in text and "calc" not in text
    assert address("evil.example") == f"{HOME}/~/+" and "not complete" in get("page.py") and "not complete" in get("unix.sh", code="$(calc)" + "c" * 20)
    assert get("brb-connect.cmd").count("\r\n") == get("brb-connect.cmd").count("\n")


def test_without_keys_the_script_and_the_programs_get_an_empty_answer():
    import streamlit_app as app

    def post(route, data, path=None, query=b""):
        async def receive():
            return {"type": "http.request", "body": data, "more_body": False}

        return asyncio.run(route(Request({"type": "http", "method": "POST", "path_params": path or {}, "query_string": query, "headers": []}, receive)))

    assert post(app.link, b"\xff\x00", {"code": "c" * 24, "what": "next"}, b"number=0&status=-").body == b""
    assert post(app.tools, b'{"id": 1, "method": "ping"}', {"token": "x"}).body == b""
    for body in (b"no", b"[" * 100_000, b'{"do": "script"}', b'{"do": "tools"}', b"[1]"):
        got = post(app.brb, body)
        assert got.status_code == 200 and json.loads(got.body)["ok"] is False


@pytest.mark.skipif(not shutil.which("node"), reason="there is no Node.js here")
@pytest.mark.parametrize("name", ["test", "radars"])
def test_the_scripts_of_the_page_can_be_read(tmp_path, name):
    file = tmp_path / f"{name}.mjs"
    file.write_text("".join((ROOT / "panel" / f"{n}.js").read_text(encoding="utf-8") for n in ("common", name)), encoding="utf-8")
    done = subprocess.run(["node", "--check", str(file)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_the_page_asks_only_brb():
    """The only other places that the scripts name are in the lines which install a program. The visitor copies them, and the page never calls them."""
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "panel").glob("*.js"))
    lines = re.compile(r'"(?:curl -fsSL|irm) https://[\w./-]+ \| (?:sh|bash|iex)"')
    assert len(lines.findall(text)) == 6
    assert set(re.findall(r"https?://([\w.-]+)", lines.sub("", text))) <= {"www.w3.org"}
    assert re.findall(r"\bfetch\((.{9})", text) == ['"api/brb"'] and not re.search(r"XMLHttpRequest|EventSource|WebSocket|sendBeacon", text)
