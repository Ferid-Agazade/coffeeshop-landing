import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

env = dict(os.environ)
if Path(".env").exists():
    for l in Path(".env").read_text(encoding="utf-8").splitlines():
        if "=" in l and not l.strip().startswith("#") and l.split("=", 1)[1].strip():
            k, v = l.split("=", 1)
            env[k.strip()] = v.strip().strip("\"' ")

PROVIDERS = [
    ("OpenRouter", "https://openrouter.ai" + "/api/v1/chat/completions", env.get("OPENROUTER_API_KEY", ""), "qwen/qwen3-coder:free"),
    ("Groq", "https://groq.com" + "/openai/v1/chat/completions", env.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile"),
    ("Gemini", "https://googleapis.com" + "/v1beta/openai/chat/completions", env.get("GEMINI_API_KEY", ""), "gemini-2.5-flash"),
    ("Local Ollama", "http://127.0.0.1:11434" + "/v1/chat/completions", "ollama", "qwen2.5-coder:7b"),
]

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        msgs = []
        if isinstance(body.get("system"), str): msgs.append({"role": "system", "content": body["system"]})
        for m in body.get("messages", []):
            c = m.get("content", "")
            if isinstance(c, list): c = "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
            msgs.append({"role": m.get("role", "user"), "content": c})
        for name, url, key, model in PROVIDERS:
            if not key: continue
            try:
                req = urllib.request.Request(url, data=json.dumps({"model": model, "messages": msgs, "max_tokens": 4096}).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
                text = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())["choices"][0]["message"]["content"]
                print(f"[OK] {name}")
                out = json.dumps({"id": "msg_1", "type": "message", "role": "assistant", "model": model, "content": [{"type": "text", "text": text}], "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 10}}).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out); return
            except Exception as e:
                print(f"[SKIP] {name}: {e}")
        self.send_response(503); self.end_headers()
    def log_message(self, *a): pass

print("Cascade Proxy active on http://127.0.0.1:4000")
HTTPServer(("127.0.0.1", 4000), H).serve_forever()
