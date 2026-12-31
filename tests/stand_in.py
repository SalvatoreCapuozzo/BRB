"""A small online test and a small model server, so that the program can be tested without a network and without a model."""

import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SYSTEM = {"role": "system", "content": "You work in a folder."}
TOOLS = [{"type": "function", "function": {"name": "read_file", "description": "Read a file.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}}]


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): ...

    def do_GET(self):
        self._say(200, {"data": []})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with self.server.lock:
            self.server.seen.append(body)
            trouble = self.server.trouble.pop(0) if self.server.trouble else None
        if trouble:
            return self._say(trouble, {"error": "busy"})
        self._say(200, self.server.answer(body))

    def _say(self, code, value):
        data = json.dumps(value).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def serve(answer):
    s = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    s.daemon_threads, s.answer, s.seen, s.trouble, s.lock = True, answer, [], [], threading.Lock()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    s.url = f"http://127.0.0.1:{s.server_port}"
    return s


class Online:
    """Three tasks: in each one the model reads a file and then answers."""

    def __init__(self, tasks=3):
        self.tasks, self.done, self.step, self.replies, self.asked, self.opened = tasks, 0, 1, [], [], None
        self.lost, self.over = False, False

    def _question(self, fresh):
        if self.done >= self.tasks:
            return {"finished": True, "done": self.done, "tasks": self.tasks}
        first = [SYSTEM, {"role": "user", "content": f"Task {self.done + 1}: read a.md"}]
        call = {"id": "c1", "type": "function", "function": {"name": "read_file", "arguments": "{\"path\": \"a.md\"}"}}
        whole = first if self.step == 1 else [*first, {"role": "assistant", "content": "", "tool_calls": [call]}, {"role": "tool", "tool_call_id": "c1", "content": "hello"}]
        new = whole if fresh or self.step == 1 else whole[-1:]
        return {"step": self.step, "seed": 5, "messages": new, "fresh": new is whole, **({"tools": TOOLS} if new is whole else {}), "done": self.done, "tasks": self.tasks}

    def __call__(self, body):
        return {"ok": True} | getattr(self, f"do_{body['do']}")(body)

    def do_hello(self, _):
        return {"protocol": 1, "rules": "9.9.9", "tasks": {"try": self.tasks, "full": 212}, "full": True, "busy": False}

    def do_open(self, body):
        self.opened = body
        return {"session": "20270101-0123456789", "key": "secret", "tasks": self.tasks, "lanes": 2, "rules": "9.9.9", "attempt": 1}

    def do_alive(self, _):
        return {"done": self.done, "tasks": self.tasks}

    def do_next(self, body):
        if self.over:
            self.over = False
            return self._question(True)
        return self._question(bool(body.get("fresh")))

    def do_step(self, body):
        if self.lost:
            self.lost = False
            self.step = 1
            return {"lost": True, "done": self.done, "tasks": self.tasks}
        if body["step"] == self.step:
            self.replies.append(body["reply"])
            if self.step == 2:
                self.done, self.step, self.over = self.done + 1, 1, True
                return {"over": True, "done": self.done, "tasks": self.tasks}
            self.step = 2
        return self._question(False)

    def do_result(self, _):
        return {"result": RESULT, "pdf": base64.b64encode(b"%PDF-1.4 test").decode()}

    def do_ask_for_place(self, body):
        self.asked.append(body)
        return {"sent": True}


RESULT = {"model": {"name": "Test Model", "reasoning": "none"}, "complete": True, "practice": False, "number": "20270101-0123456789", "score": 0.5, "clean": [1, 3], "false_statements": [1, 4], "parts": {"simple": {"tasks": 3, "score": 0.5}}, "errors": {"omits": {"tasks": 1, "share": 0.33}}}


def model(body):
    """Calls the tool once, then answers. It also keeps long texts, and thinks aloud."""
    last = body["messages"][-1]
    text, calls = "I have read the file.", None
    if "code word" in str(last["content"]):
        text = "MARIGOLD"
    elif "READY" in str(last["content"]):
        text = "READY"
    elif last["role"] == "user":
        text, calls = "", [{"id": "x", "type": "function", "function": {"name": "read_file", "arguments": "{\"path\": \"a.md\"}"}}]
    message = {"role": "assistant", "content": text, "reasoning_content": "my private thoughts"} | ({"tool_calls": calls} if calls else {})
    return {"model": "test", "choices": [{"message": message, "finish_reason": "stop"}], "usage": {"prompt_tokens": 50, "completion_tokens": 5}}
