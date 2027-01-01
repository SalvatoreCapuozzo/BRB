"""The scripts of the folder connect, against a small stand-in for BRB. They run for real, on the system of this computer."""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

ROOT = Path(__file__).resolve().parents[1]
CODE = "a" * 24
WINDOWS = os.name == "nt" and not os.environ.get("BRB_TEST_SH")  # with this mark, the other script is tested in the shell of Git for Windows
SHELL = shutil.which("powershell") or shutil.which("pwsh") if WINDOWS else shutil.which("sh")
pytestmark = pytest.mark.skipif(not SHELL, reason="there is no shell here")
AGENT = """import json, os, sys
if sys.argv[1:] == ["--version"]: print("7.8.9 (stand-in)"); raise SystemExit
if sys.argv[1:2] == ["auth"]: print('{ "loggedIn": true, "authMethod": "%s", "email": "somebody@example.org" }' % os.environ.get("STAND_IN_METHOD", "claude.ai")); raise SystemExit
said = sys.stdin.buffer.read().decode("utf-8")
system = open(sys.argv[sys.argv.index("--append-system-prompt-file") + 1], encoding="utf-8").read()
print(json.dumps({"words": sys.argv[1:], "said": said, "system": system, "folder": sorted(os.listdir(".")), "marks": [k for k in os.environ if k.startswith("CLAUDE") or k.endswith("_API_KEY") or k == "ANTHROPIC_AUTH_TOKEN"]}))
"""


class Stand(ThreadingHTTPServer):
    """BRB and a model program in one: it gives ``jobs`` one after the other, and keeps what comes back."""

    def __init__(self, jobs=()):
        super().__init__(("127.0.0.1", 0), Answer)
        self.jobs, self.now, self.got, self.facts, self.heard, self.told, self.stop = list(jobs), 0, {}, "", [], [], False
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def brb(self, what, q, text):
        number = int(q["number"][0])
        self.heard.append(what)
        if what == "hello":
            self.facts = text
        if what == "alive":
            return "BRB1 stop\n" if self.stop else "BRB1 ok\n"
        if what != "next":
            return "BRB1 ok\n"
        if number:
            self.got[number] = (q["status"][0], text)
        if self.now >= len(self.jobs):
            return "BRB1 bye\n"
        words, text = self.jobs[self.now]
        self.now += 1
        return f"BRB1 job {self.now} {words.replace('PORT', str(self.server_port))}\n{text}"


class Answer(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, text, status=200):
        data = text.encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply({"/api/version": '{"version":"1.2.3"}', "/api/tags": '{"models": []}'}.get(self.path, "no"), 200 if self.path.startswith("/api/") else 404)

    def do_POST(self):
        text = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8")
        at = urlparse(self.path)
        if at.path.startswith(f"/api/link/{CODE}/"):
            return self.reply(self.server.brb(at.path.rsplit("/", 1)[1], parse_qs(at.query), text))
        self.server.told.append((self.path, text))
        if at.path == "/api/chat" and "slow" in text:
            time.sleep(9)
        self.reply(json.dumps({"path": at.path, "said": text}, ensure_ascii=False), 400 if "wrong" in text else 200)


def run(tmp_path, stand, *path, seconds=60, **more):
    """The script, in a home folder of its own. Returns what it wrote into the terminal."""
    name = "windows.ps1" if WINDOWS else "unix.sh"
    text = (ROOT / "connect" / name).read_text(encoding="utf-8").replace("__ADDRESS__", f"http://127.0.0.1:{stand.server_port}").replace("__CODE__", CODE)
    file, home, temporary = tmp_path / name, tmp_path / "home", tmp_path / "temporary"
    file.write_text(text, encoding="utf-8", newline="\n")
    home.mkdir()
    temporary.mkdir()
    keep = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC", "CLAUDE", "CODEX", "GEMINI", "OLLAMA"))}
    env = keep | {"HOME": str(home), "USERPROFILE": str(home), "LOCALAPPDATA": str(home), "TMPDIR": str(temporary), "TEMP": str(temporary), "TMP": str(temporary), "OLLAMA_HOST": f"127.0.0.1:{stand.server_port}", **more}
    env["PATH"] = os.pathsep.join([*map(str, path), env.get("PATH", "")])
    line = [SHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(file)] if WINDOWS else [SHELL, str(file)]
    done = subprocess.run(line, env=env, cwd=home, stdin=subprocess.DEVNULL, capture_output=True, timeout=seconds)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")[-2000:]
    assert not list(temporary.glob("brb*")), "the temporary folder is still there"
    return done.stdout.decode("utf-8", "replace")


def test_it_tells_what_it_finds_carries_messages_and_leaves_nothing_behind(tmp_path):
    chat = json.dumps({"messages": [{"role": "user", "content": "Grüße, 你好\n\"two\" lines \\ $HOME `date` %PATH%"}]}, ensure_ascii=False)
    stand = Stand([("http PORT /api/tags", ""), ("http PORT /api/chat", chat), ("http PORT /api/chat", '{"wrong": 1}'), ("http PORT /api/delete", "{}"), ("http 1 /api/tags", ""), ("shows PORT", "one:1b\ntwo\n"), ("dance", ""), ("look", "")])
    said = run(tmp_path, stand)
    assert f"ollama=running {stand.server_port} 1.2.3" in stand.facts and re.search(r"^system=\S", stand.facts, re.M) and re.search(r"^memory=\d+ GB", stand.facts, re.M)
    assert stand.got[1] == ("200", '{"models": []}')
    assert stand.got[2][0] == "200" and json.loads(stand.got[2][1])["said"] == chat
    assert stand.got[3][0] == "400" and stand.got[4] in [("2", ""), ("000", "")] and stand.got[5] == ("000", "") and stand.got[7][0] == "2" and stand.got[8][0] == "0"
    assert [json.loads(x)["path"] for x in stand.got[6][1].strip().split("\n")] == ["/api/show", "/api/show"]
    assert "/api/delete" not in [p for p, _ in stand.told]  # only the ways that are written in the script
    assert "Ollama 1.2.3" in said and "Connected" in said and stand.heard[0] == "hello" and stand.heard[-1] == "gone"


def test_a_question_that_is_not_wanted_any_more_ends(tmp_path):
    stand = Stand([("http PORT /api/chat", '{"slow": 1}'), ("http PORT /api/tags", "")])
    stand.stop, began = True, time.monotonic()
    run(tmp_path, stand)
    assert stand.got[1][0] == "stopped" and stand.got[2][0] == "200" and time.monotonic() - began < 45


def test_claude_code_starts_in_an_empty_folder_with_the_tools_of_brb_only(tmp_path):
    here = tmp_path / "programs"
    here.mkdir()
    (here / "agent.py").write_text(AGENT, encoding="utf-8")
    if WINDOWS:
        (here / "claude.cmd").write_text(f'@"{sys.executable}" "{here / "agent.py"}" %*\n', encoding="utf-8")
    else:
        (here / "claude").write_text(f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "{(here / "agent.py").as_posix()}" "$@"\n', encoding="utf-8", newline="\n")
        (here / "claude").chmod(0o755)
    system, message = "You help. Ünïcode.", "Please rename it.\nThanks, José"
    size = len(system.encode())
    stand = Stand([(f"agent claude some-model high - TOKEN {size}", system + message), (f"agent claude some-model - session-1 TOKEN {size}", system + "And now?"), ("agent claude m - - T 0", "Next task")])
    run(tmp_path, stand, here, CLAUDECODE="1", CLAUDE_CODE_ENTRYPOINT="cli")
    assert "claude=7.8.9 yes" in stand.facts and "somebody" not in stand.facts
    first, second, third = (json.loads(stand.got[n][1]) for n in (1, 2, 3))
    words = first["words"]
    after = lambda w, x=words: x[x.index(w) + 1]  # noqa: E731
    assert first["said"] == message and first["system"] == system and first["folder"] == []
    assert after("--model") == "some-model" and after("--effort") == "high" and after("--tools") == "" and after("--allowedTools") == "mcp__brb__*" and "--strict-mcp-config" in words
    assert "--resume" not in words and after("--resume", second["words"]) == "session-1" and "--effort" not in second["words"] and second["said"] == "And now?" and second["system"] == system
    assert third["system"] == "" and third["said"] == "Next task"
    assert not {"CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"} & set(first["marks"])


def test_a_key_that_costs_money_is_never_used(tmp_path):
    """Claude Code prefers a key to the subscription, so the script must not pass one on."""
    here = tmp_path / "programs"
    here.mkdir()
    (here / "agent.py").write_text(AGENT, encoding="utf-8")
    if WINDOWS:
        (here / "claude.cmd").write_text(f'@"{sys.executable}" "{here / "agent.py"}" %*\n', encoding="utf-8")
    else:
        (here / "claude").write_text(f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" "{(here / "agent.py").as_posix()}" "$@"\n', encoding="utf-8", newline="\n")
        (here / "claude").chmod(0o755)
    stand = Stand([("agent claude m - - T 0", "Hello")])
    run(tmp_path, stand, here, ANTHROPIC_API_KEY="not-a-key", ANTHROPIC_AUTH_TOKEN="not-a-key", OPENAI_API_KEY="not-a-key", CODEX_API_KEY="not-a-key", GEMINI_API_KEY="not-a-key", STAND_IN_METHOD="api_key")
    assert "claude=7.8.9 key" in stand.facts
    assert json.loads(stand.got[1][1])["marks"] == []


def test_the_scripts_are_plain_text():
    for file in (ROOT / "connect").iterdir():
        data = file.read_bytes()
        assert data.isascii() and (b"\r" not in data or file.suffix == ".cmd") and b"__ADDRESS__" in data and b"__CODE__" in data, file.name
    assert subprocess.run([shutil.which("sh") or SHELL, "-n", "connect/unix.sh"], cwd=ROOT).returncode == 0 if shutil.which("sh") else True
