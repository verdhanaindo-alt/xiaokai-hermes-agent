"""Tes melalui server HTTP lokal tanpa memakai token atau database asli."""

import os, json, threading, sys, types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ["NO_PROXY"] = "127.0.0.1,localhost"
calls = []


class Gateway(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, d):
        b = json.dumps(d).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self.send_json({"data": [{"id": "test-model", "context_length": 131072}]})

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        calls.append(data)
        print(
            "API",
            self.path,
            data.get("stream"),
            [x["function"]["name"] for x in data.get("tools", [])],
            flush=True,
        )
        msg = {"role": "assistant", "content": "Jawaban teruji."}
        finish = "stop"
        if len(calls) == 1:
            finish = "tool_calls"
            msg = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "type": "function",
                        "id": "call_x",
                        "function": {
                            "name": "xiaokai_read",
                            "arguments": json.dumps({"resource": "github"}),
                        },
                    }
                ],
            }
        if data.get("stream"):
            if "tool_calls" in msg:
                msg["tool_calls"][0]["index"] = 0
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, f in [(msg, None), ({}, finish)]:
                chunk = {
                    "id": "chatcmpl-1",
                    "object": "chat.completion.chunk",
                    "created": 1,
                    "model": "test-model",
                    "choices": [{"index": 0, "delta": delta, "finish_reason": f}],
                }
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
            return
        self.send_json(
            {
                "id": "chatcmpl-1",
                "object": "chat.completion",
                "created": 1,
                "model": "test-model",
                "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                "usage": {
                    "prompt_tokens": 800,
                    "completion_tokens": 10,
                    "total_tokens": 810,
                },
            }
        )


server = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
threading.Thread(target=server.serve_forever, daemon=True).start()
os.environ.update(
    ALLOWED_USER_ID="123",
    LLM_API_KEY="dummy",
    LLM_MODEL="test-model",
    LLM_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1",
)
import main, engine

main.head = lambda: "commit-ujiku"
assert main.health()["engine"] == engine.SOURCE
try:
    main.BASE = "https://gateway.invalid"
    original_run = engine.run
    engine.run = lambda stage, role, data, base, key, model: original_run(
        stage, role, data, f"http://127.0.0.1:{server.server_port}/v1", key, model
    )
    text = main.ai(
        "diskusi",
        "Identitas Xiaokai",
        {"tugas": "cek repo", "riwayat": [["Halo", "Selamat pagi"]]},
    )
    assert text == "Jawaban teruji." and len(calls) == 2
    assert "commit-ujiku" in json.dumps(calls[1]["messages"])
    assert "Identitas Xiaokai" in json.dumps(calls[0]["messages"])
    print("PASS", engine.SOURCE)
finally:
    server.shutdown()
