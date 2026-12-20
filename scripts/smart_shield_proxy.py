import os, json, time, subprocess, re, urllib.request, urllib.error, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8089

def find_freeLLM_api_port():
    """Only forward credentials to an IPv4 listener owned by FreeLLMAPI."""
    import csv
    from pathlib import Path
    tasks = subprocess.check_output(
        ["tasklist", "/FI", "IMAGENAME eq FreeLLMAPI.exe", "/FO", "CSV", "/NH"],
        timeout=10, errors="replace", text=True)
    owners = {r[1] for r in csv.reader(tasks.splitlines())
              if len(r) >= 2 and r[0].casefold() == "freellmapi.exe"}
    stats = subprocess.check_output(["netstat", "-ano", "-p", "tcp"],
                                    timeout=10, errors="replace", text=True)
    ports = set()
    for line in stats.splitlines():
        fields = line.split()
        if len(fields) != 5 or fields[0] != "TCP" or fields[-1] not in owners:
            continue
        host, _, port = fields[1].rpartition(":")
        if host in ("127.0.0.1", "0.0.0.0") and fields[2] == "0.0.0.0:0" and port.isdigit():
            ports.add(int(port))
    ports.discard(PORT)
    try:
        cfg = Path(os.environ["APPDATA"]) / "FreeLLMAPI" / "config.json"
        preferred = int(json.loads(cfg.read_text("utf-8-sig"))["port"])
    except (OSError, KeyError, ValueError, TypeError):
        preferred = 31415
    if 31415 in ports:
        return "http://127.0.0.1:31415"
    if preferred in ports:
        return f"http://127.0.0.1:{preferred}"
    if len(ports) == 1:
        return f"http://127.0.0.1:{ports.pop()}"
    raise RuntimeError("Start FreeLLMAPI and check its listening port.")


UPSTREAM = find_freeLLM_api_port()

def load_env():
    env_path = os.path.join(ROOT, ".env")
    cfg = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg

ENV = load_env()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or ENV.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID") or ENV.get("TELEGRAM_CHAT_ID", "1646307627")
LAST_SOS_TIME = 0

def send_tg_sos(text):
    global LAST_SOS_TIME
    if not BOT_TOKEN or "???" in BOT_TOKEN:
        return
    if time.time() - LAST_SOS_TIME < 120:
        return
    LAST_SOS_TIME = time.time()
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text[:3900]}).encode("utf-8")
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=8)
    except Exception:
        pass

def sanitize_422_payload(raw_bytes):
    try:
        obj = json.loads(raw_bytes.decode("utf-8"))
        if isinstance(obj, dict):
            obj.pop("thinking", None)
            obj.pop("metadata", None)
            obj.pop("context_management", None)
            if "messages" in obj and isinstance(obj["messages"], list):
                cleaned_msgs = []
                for m in obj["messages"]:
                    if isinstance(m, dict):
                        c = m.get("content")
                        if isinstance(c, list):
                            c = [b for b in c if isinstance(b, dict) and b.get("type") != "image"]
                            if not c:
                                c = [{"type": "text", "text": "."}]
                            m["content"] = c
                        elif c in ("", None):
                            m["content"] = "."
                        cleaned_msgs.append(m)
                obj["messages"] = cleaned_msgs
        return json.dumps(obj, ensure_ascii=False).encode("utf-8")
    except Exception:
        return raw_bytes

class ShieldHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _forward(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length > 0 else None
        if not self.path.startswith("/v1/"):
            return self.send_error(404)
        target_url = UPSTREAM + self.path
        if body and self.path.startswith("/v1/messages"):
            try:
                obj = json.loads(body)
                if obj.get("model") in ("gpt-oss-120b", "qwen3.8-27b"):
                    obj["max_tokens"] = min(int(obj.get("max_tokens", 4096)), 8192)
                    obj.pop("thinking", None)
                    obj.pop("output_config", None)
                    body = json.dumps(obj).encode()
            except (TypeError, ValueError, AttributeError):
                return self.send_error(400)

        fwd_headers = {}
        for k, v in self.headers.items():
            if k.lower() not in ("host", "content-length", "connection", "transfer-encoding"):
                fwd_headers[k] = v

        auth = self.headers.get("Authorization", "")
        if auth.lower().startswith("bearer freellmapi-"):
            fwd_headers = {k: v for k, v in fwd_headers.items() if k.lower() not in ("authorization", "x-api-key")}
            fwd_headers["x-api-key"] = auth[7:]

        last_err = "Unknown error"
        for attempt in range(1, 4):
            try:
                req = urllib.request.Request(target_url, data=body, headers=fwd_headers, method=self.command)
                with urllib.request.urlopen(req, timeout=70) as resp:
                    stream = resp.headers.get_content_type() == "text/event-stream"
                    resp_body = b"" if stream else resp.read()
                    self.send_response(resp.status)
                    for hk, hv in resp.headers.items():
                        if hk.lower() not in ("transfer-encoding", "connection", "content-length"):
                            self.send_header(hk, hv)
                    if stream:
                        self.send_header("Connection", "close")
                        self.close_connection = True
                        self.end_headers()
                        try:
                            for line in resp:
                                self.wfile.write(line)
                                self.wfile.flush()
                        except OSError:
                            pass
                        return
                    self.send_header("Content-Length", str(len(resp_body)))
                    self.end_headers()
                    self.wfile.write(resp_body)
                    return
            except urllib.error.HTTPError as e:
                code = e.code
                err_txt = ""
                try:
                    err_txt = e.read().decode("utf-8", errors="ignore")[:300]
                except Exception:
                    pass
                last_err = f"HTTP {code}: {err_txt}"

                if code == 422 and body and attempt == 1:
                    body = sanitize_422_payload(body)
                    time.sleep(1.5)
                    continue
                if code == 429 and attempt == 1:
                    time.sleep(2)
                    continue
                if code in (500, 502, 503, 504):
                    time.sleep(5)
                    continue

                self.send_response(code)
                self.end_headers()
                self.wfile.write(err_txt.encode("utf-8"))
                return
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception as ex:
                last_err = str(ex)
                time.sleep(5)

        send_tg_sos(f"Proxy on port {PORT} could not reach {UPSTREAM} after 3 attempts.")
        self.send_response(503)
        self.end_headers()
        self.wfile.write(f'{{"error":"Proxy exhausted 3 attempts: {last_err}"}}'.encode("utf-8"))

    def do_GET(self): self._forward()
    def do_POST(self): self._forward()
    def do_PUT(self): self._forward()
    def do_DELETE(self): self._forward()
    def do_OPTIONS(self): self._forward()

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ShieldHandler)
    print(f"Smart Shield Proxy running on 127.0.0.1:{PORT} -> {UPSTREAM}")
    server.serve_forever()
