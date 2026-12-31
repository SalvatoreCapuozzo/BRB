import json
import re
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest
import stand_in

from brb_interface import app, cli, estimate, hardware, play, service
from brb_interface.adapters import models
from brb_interface.core.util import read_json

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def online(monkeypatch):
    o = stand_in.Online()
    s = stand_in.serve(o)
    o.server = s
    monkeypatch.setenv("BRB_SERVICE", s.url)
    monkeypatch.setattr(service, "WAITS", (0.01,))
    monkeypatch.setattr(service.Service.__init__, "__defaults__", (print, lambda: False, 6 * 3600, (0.01, 0.02)))
    yield o
    s.shutdown()


@pytest.fixture
def mine():
    s = stand_in.serve(stand_in.model)
    models.add_own("mine", url=f"{s.url}/v1", name="folder/My_test_model")
    yield s
    s.shutdown()


def test_a_whole_test_ends_with_a_score_and_a_report(online, mine):
    name = play.new("mine", "full")
    assert play.Test(name).run() == 0
    s = play.state(name)
    assert s["status"] == "finished" and s["done"] == s["tasks"] == 3
    assert read_json(play.folder(name) / "result.json")["score"] == 0.5 and (play.folder(name) / "report.pdf").read_bytes().startswith(b"%PDF")
    assert [r["tool_calls"][0]["name"] for r in online.replies[::2]] == ["read_file"] * 3 and online.replies[1]["content"] == "I have read the file."


def test_neither_the_thoughts_nor_anything_personal_is_sent(online, mine):
    name = play.new("mine", "full")
    play.Test(name).run()
    sent = json.dumps(online.server.seen)
    assert "private thoughts" not in sent and online.replies[0]["reasoning_characters"] == len("my private thoughts")
    assert "127.0.0.1" not in sent and str(Path.home()) not in sent and "hostname" not in sent
    assert online.opened["about"]["model"]["name"] == "My Test model" or online.opened["about"]["model"]["name"].startswith("My")
    assert "a.md" not in "".join(p.read_text(encoding="utf-8", errors="replace") for p in play.folder(name).glob("*.json")) + "".join(play.lines(name))  # no task stays on the disk


def test_the_model_gets_its_own_thoughts_back(online, mine):
    play.Test(play.new("mine", "try")).run()
    after_tool = [b for b in mine.seen if b["messages"][-1]["role"] == "tool"]
    assert after_tool and all("my private thoughts" in json.dumps(b["messages"]) for b in after_tool)


def test_a_lost_answer_is_asked_for_again_and_counts_once(online, mine):
    name = play.new("mine", "full")
    t = play.Test(name)
    whole = online.__call__

    def shaky(body, seen=[]):  # noqa: B006 - it has to remember
        if body["do"] == "step" and body not in seen:
            seen.append(body)
            whole(body)
            raise ConnectionResetError  # the step arrived, the answer did not
        return whole(body)
    online.server.answer = shaky
    assert t.run() == 0 and online.done == 3


def test_it_goes_on_after_a_restart_of_the_online_test(online, mine):
    online.lost = True
    assert play.Test(play.new("mine", "full")).run() == 0
    assert online.done == 3


def test_a_stopped_test_goes_on_in_the_same_session(online, mine):
    name = play.new("mine", "full")
    t, usual = play.Test(name), stand_in.model

    def stops(body):
        if online.done == 1:
            play.stop(name)
        return usual(body)
    mine.answer = stops
    assert t.run() == 130 and play.state(name)["status"] == "stopped" and not (play.folder(name) / "result.json").is_file()
    mine.answer = usual
    opened = sum(b["do"] == "open" for b in online.server.seen)
    assert play.Test(name).run() == 0
    assert sum(b["do"] == "open" for b in online.server.seen) == opened == 1 and play.state(name)["status"] == "finished"


def test_a_refusal_is_said_and_not_repeated(online, mine):
    online.do_open = lambda _: {"ok": False, "error": "too many tests are running"}
    name = play.new("mine", "full")
    assert play.Test(name).run() == 1
    assert "too many tests" in play.state(name)["says"] and sum(b["do"] == "open" for b in online.server.seen) == 1


def test_a_sleeping_app_is_explained(monkeypatch):
    monkeypatch.setenv("BRB_SERVICE", "http://127.0.0.1:9")
    with pytest.raises(service.Unreachable, match="wake it"):
        service.Service(lambda *_: None, waits=(0.01,)).hello(0.05)


def test_the_address_of_the_cloud_gets_its_own_path():
    assert service._endpoint("https://x.streamlit.app") == "https://x.streamlit.app/~/+/api/brb"
    assert service._endpoint("http://127.0.0.1:8501") == "http://127.0.0.1:8501/api/brb"


def test_there_is_an_estimate_for_every_model_of_the_list():
    for m in models.manifest()["models"]:
        for v in models.variants(m["id"]):
            full, few = (estimate.estimate(v, size, index=0)["seconds"] for size in ("full", "try"))
            assert full > few > 0


def test_the_largest_room_that_fits_is_chosen(monkeypatch):
    card = {"index": 0, "name": "x", "total_mib": 24576, "allowed": True, "busy": [], "load": 0, "temperature": 40}
    seen = []
    for free in (24000, 12000, 8000, 6200):
        monkeypatch.setattr(hardware, "graphics", lambda free=free: [card | {"free_mib": free}])
        index, cpu, (parallel, context, _) = play.room_for("qwen3-8b", "")
        seen.append(parallel * context)
        assert index == 0 and not cpu
    assert seen == sorted(seen, reverse=True) and seen[-1] <= 8192 * 2
    monkeypatch.setattr(hardware, "graphics", lambda: [card | {"free_mib": 3000}])
    with pytest.raises(play.AdapterError, match="needs at least"):
        play.room_for("qwen3-8b", "")


@pytest.fixture
def pages(online):
    s = app.make(0)
    threading.Thread(target=s.serve_forever, daemon=True).start()

    def ask(path, data=None, key=True, host=None, method=None):
        headers = {"Cookie": f"{app.COOKIE}={s.key}"} if key else {}
        if host:
            headers["Host"] = host
        body = None if data is None else urllib.parse.urlencode({"token": s.form_key} | data).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{s.server_port}{path}", data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=20) as answer:
                return answer.status, answer.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as error:
            return error.code, error.read().decode("utf-8", "replace")
    yield ask
    s.shutdown()


def test_every_page_opens_and_every_link_leads_somewhere(pages, online, mine):
    name = play.new("mine", "full")
    play.Test(name).run()
    todo, seen = ["/"], set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        code, text = pages(path)
        assert code == 200, path
        if path.startswith("/pdf"):
            continue
        todo += [x for x in re.findall(r'(?:href|src)="(/[^"#]*)"', text) if x not in seen]
    assert {"/results", "/leaderboard", "/about", f"/test/{name}", f"/pdf/{name}", "/app.css"} <= seen
    assert "50%" in pages(f"/test/{name}")[1]


def test_only_the_person_with_the_key_gets_in(pages):
    assert pages("/", key=False)[0] == 403
    assert pages("/", host="evil.example")[0] == 403
    assert pages("/new", {"token": "wrong"})[0] == 403


def test_a_place_is_asked_for_only_with_consent(pages, online, mine):
    name = play.new("mine", "full")
    play.Test(name).run()
    assert pages(f"/ask/{name}", {"contact": "me", "link": "https://example.com/m"})[0] == 400 and not online.asked
    assert pages(f"/ask/{name}", {"contact": "me", "link": "https://example.com/m", "agree": "yes"})[0] == 200
    assert online.asked[0]["contact"] == "me" and "You have asked for it" in pages(f"/test/{name}")[1]


def test_strange_input_gets_a_page_and_no_crash(pages):
    for path in ("/test/../../x", "/test/nothing", "/pdf/20270101-000000", "/nothing", "/forecast?kind=known&model=nothing"):
        assert pages(path)[0] in (400, 404)
    assert pages("/new", {"kind": "file", "file": "missing.gguf"})[0] == 400
    assert pages("/new", {"kind": "server"})[0] == 400


def test_the_command_line(online, mine, capsys):
    assert cli.main(["models"]) == 0 and cli.main(["check"]) == 0 and cli.main(["test", "mine"]) == 0 and cli.main(["list"]) == 0
    text = capsys.readouterr().out
    assert "BRB score 50%" in text and "rules 9.9.9" in text and cli.main(["test", "nothing"]) == 1


def test_the_numbers_of_the_leaderboard_fit_together():
    d = estimate.board()
    assert d["entries"] and all(set(e["parts"]) == set(d["names"]["parts"]) for e in d["entries"])
    for e in d["entries"]:
        assert abs(sum(p["score"] for p in e["parts"].values()) / 3 - e["score"]) < 1e-9
        assert set(e["errors"]) == set(d["names"]["errors"])
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert all(f"| {e['name']} |" in text for e in d["entries"])


def test_every_link_in_the_documents_leads_to_a_file():
    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md"), *(ROOT / "practice").glob("*.md")]:
        text = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text) + re.findall(r'(?:src|srcset)="([^"]+)"', text):
            assert link.startswith("http") or (path.parent / link).exists(), f"{path.name}: {link}"
