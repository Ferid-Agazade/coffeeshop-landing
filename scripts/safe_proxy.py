import time
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TARGET = "http://127.0.0.1:31415"
LAST_REQ = 0.0

class SafeProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _forward(self, method):
        global LAST_REQ
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length > 0 else None
        headers = {
            k: v for k, v in self.headers.items()
            if k.lower() not in ("host", "content-length", "connection", "transfer-encoding")
        }

        wait_times = [3, 6, 12, 20, 30, 45, 60, 60, 60, 60]
        for attempt in range(len(wait_times) + 1):
            gap = time.time() - LAST_REQ
            if gap < 1.5:
                time.sleep(1.5 - gap)
            LAST_REQ = time.time()

            req = urllib.request.Request(TARGET + self.path, data=body, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    self.send_response(resp.status)
                    for k, v in resp.getheaders():
                        if k.lower() not in ("transfer-encoding", "connection"):
                            self.send_header(k, v)
                    self.end_headers()
                    while True:
                        chunk = resp.read(4096)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    return
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503, 504) and attempt < len(wait_times):
                    delay = wait_times[attempt]
                    print(f"[429-Shield] Code {e.code}, retry {attempt+1} in {delay}s...")
                    time.sleep(delay)
                    continue
                err_body = e.read()
                self.send_response(e.code)
                self.end_headers()
                self.wfile.write(err_body)
                return
            except Exception as e:
                if attempt < len(wait_times):
                    time.sleep(3)
                    continue
                self.send_response(502)
                self.end_headers()
                self.wfile.write(str(e).encode("utf-8"))
                return

    def do_GET(self):
        self._forward("GET")

    def do_POST(self):
        self._forward("POST")

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 31416), SafeProxyHandler)
    print("[429-Shield] Proxy running on http://127.0.0.1:31416 -> 31415")
    server.serve_forever()
