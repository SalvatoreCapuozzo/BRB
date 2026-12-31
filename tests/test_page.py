"""The page, its data, its scripts and the files that set Ollama up."""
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


def test_every_offered_model_has_a_size_and_ways_to_reason():
    offers = {k: m for k, m in data("models").items() if m.get("offer")}
    assert len(offers) >= 5 and all(m["gb"] > 0 and (m["values"] is None or any(m["values"])) for m in offers.values())


def test_the_setup_files_hold_the_address_of_the_page():
    from streamlit_app import HOME, SETUP, page_of, setup

    def get(name, host=""):
        return asyncio.run(setup(Request({"type": "http", "method": "GET", "path_params": {"name": name}, "headers": [(b"host", host.encode())]}))).body.decode()

    for name in SETUP:
        for host, address in (("brb.example", HOME), ("localhost:8501", "http://localhost:8501"), ("localhost:1\" & calc", HOME)):
            text = get(name, host)
            assert address in text and "__PAGE__" not in text and "calc" not in text
    assert page_of("evil.example") == HOME and json.loads(get("page.py"))["ok"] is False
    assert (ROOT / "setup" / "windows.cmd").read_bytes().count(b"\r\n") == (ROOT / "setup" / "windows.cmd").read_bytes().count(b"\n")


@pytest.mark.skipif(not shutil.which("sh"), reason="there is no sh here")
def test_the_setup_script_for_macos_and_ubuntu_can_be_read():
    assert subprocess.run(["sh", "-n", "setup/unix.sh"], cwd=ROOT).returncode == 0 and b"\r" not in (ROOT / "setup" / "unix.sh").read_bytes()


@pytest.mark.skipif(not shutil.which("node"), reason="there is no Node.js here")
@pytest.mark.parametrize("name", ["test", "radars"])
def test_the_scripts_of_the_page_can_be_read(tmp_path, name):
    file = tmp_path / f"{name}.mjs"
    file.write_text("".join((ROOT / "panel" / f"{n}.js").read_text(encoding="utf-8") for n in ("common", name)), encoding="utf-8")
    done = subprocess.run(["node", "--check", str(file)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_the_page_asks_only_this_computer_and_brb():
    """The scripts name no other place on the network."""
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "panel").glob("*.js"))
    assert {m for m in re.findall(r"https?://([\w.-]+)", text)} <= {"127.0.0.1", "www.w3.org"}
