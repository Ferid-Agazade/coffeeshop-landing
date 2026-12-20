import os, json, time, subprocess, re, urllib.request, urllib.error, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = r"C:\Users\Fuad\Desktop\Coffeeshop landing"
PORT = 8089

def _run_tasklist(pid):
    """Run tasklist for a given PID and return output."""
    try:
        result = subprocess.run(
            ['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'],
            capture_output=True, text=True, timeout=10
        )
        return result.stdout
    except Exception:
        return ""

def find_freeLLM_api_port():
    """Автопоиск порта процесса FreeLLMAPI.exe через netstat -ano и PowerShell Get-NetTCPConnection."""
    # Сначала пробуем netstat -ano
    try:
        result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True, timeout=10)
        for line in result.stdout.splitlines():
            match = re.search(r'127\.0\.0\.1:(\d+)\s+LISTENING\s+(\d+)', line)
            if match:
                port = int(match.group(1))
                pid = int(match.group(2))
                proc_output = _run_tasklist(pid)
                if 'FreeLLMAPI' in proc_output or 'freeLLMAPI' in proc_output.lower():
                    return f"http://127.0.0.1:{port}"
    except Exception:
        pass

    # Fallback: PowerShell Get-NetTCPConnection
    try:
        ps_cmd = (
            'Get-NetTCPConnection -LocalPort 31415 | '
            'Where-Object {$_.State -eq \"Listen\"} | '
            'Select-Object -ExpandProperty LocalPort'
        )
        ps_result = subprocess.run(
            ['powershell', '-Command', ps_cmd],
            capture_output=True, text=True, timeout=15
        )
        if ps_result.stdout.strip().isdigit():
            port = int(ps_result.stdout.strip())
            ps_pid_cmd = (
                f'Get-NetTCPConnection -LocalPort {port} | '
                'ForEach-Object {$_.OwningProcess}'
            )
            ps_pid_result = subprocess.run(
                ['powershell', '-Command', ps_pid_cmd],
                capture_output=True, text=True, timeout=15
            )
            pid_match = re.search(r'\d+', ps_pid_result.stdout)
            if pid_match:
                pid = int(pid_match.group())
                proc_output = _run_tasklist(pid)
                if 'FreeLLMAPI' in proc_output or 'freeLLMAPI' in proc_output.lower():
                    return f"http://127.0.0.1:{port}"
    except Exception:
        pass

    # Default fallback
    return "http://127.0.0.1:31415"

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
        url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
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
        target_url = UPSTREAM + self.path

        fwd_headers = {}
        for k, v in self.headers.items():
            if k.lower() not in ("host", "content-length", "connection", "transfer-encoding"):
                fwd_headers[k] = v

        last_err = "Unknown error"
        for attempt in range(1, 11):
            try:
                req = urllib.request.Request(target_url, data=body, headers=fwd_headers, method=self.command)
                with urllib.request.urlopen(req, timeout=180) as resp:
                    resp_body = resp.read()
                    self.send_response(resp.status)
                    for hk, hv in resp.headers.items():
                        if hk.lower() not in ("transfer-encoding", "connection", "content-length"):
                            self.send_header(hk, hv)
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

                if code == 422 and body:
                    body = sanitize_422_payload(body)
                    time.sleep(1.5)
                    continue
                if code == 429:
                    time.sleep(12)
                    continue
                if code in (500, 502, 503, 504):
                    time.sleep(5)
                    continue

                self.send_response(code)
                self.end_headers()
                self.wfile.write(err_txt.encode("utf-8"))
                return
            except Exception as ex:
                last_err = str(ex)
                time.sleep(5)

        send_tg_sos(f"🚨 КРИТИЧЕСКИЙ СБОЙ ПРОКСИ (8089) после 10 попыток:\n{last_err}\nПроверь FreeLLMAPI (порт 8080) на ПК.")
        self.send_response(503)
        self.end_headers()
        self.wfile.write(f'{{"error":"Proxy exhausted 10 retries: {last_err}"}}'.encode("utf-8"))

    def do_GET(self): self._forward()
    def do_POST(self): self._forward()
    def do_PUT(self): self._forward()
    def do_DELETE(self): self._forward()
    def do_OPTIONS(self): self._forward()

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ShieldHandler)
    print(f"Smart Shield Proxy running on 127.0.0.1:{PORT} -> {UPSTREAM}")
    server.serve_forever()








