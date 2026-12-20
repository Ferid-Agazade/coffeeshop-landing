import sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'): sys.stderr.reconfigure(encoding='utf-8', errors='replace')
#!/usr/bin/env python3
"""Web Panel - dark mode control center for the 12-agent army on port 8787."""

import json
import glob
import os
import subprocess
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

PORT = 8787
LOG_FILE = "logs/web_panel.log"
LOG_LINES = []

AGENTS = ["orchestrator", "watchdog_healer", "baku_analyst", "prompt_engineer",
          "frontend_builder", "github_deployer", "lead_prospector", "video_agent",
          "morning_agent", "report_agent", "analytics_agent", "trend_agent", "social_agent"]

AGENT_DIR = "agent_army"
REPORTS_DIR = os.path.join(AGENT_DIR, "reports")


def log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    LOG_LINES.append(line)
    if len(LOG_LINES) > 500:
        LOG_LINES.pop(0)
    try:
        os.makedirs("logs", exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def latest_report(agent):
    pattern = os.path.join(REPORTS_DIR, f"{agent}_*.json")
    files = glob.glob(pattern)
    if not files:
        return None
    files.sort(key=lambda p: os.path.getctime(p), reverse=True)
    try:
        with open(files[0], "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def agent_status(agent):
    run_file = os.path.join(AGENT_DIR, agent, "run.py")
    report = latest_report(agent)
    files = glob.glob(os.path.join(REPORTS_DIR, f"{agent}_*.json"))
    return {
        "name": agent,
        "run_exists": os.path.exists(run_file),
        "report_file": files[0].split("/")[-1] if files else None,
        "report_ok": report is not None
    }


def load_prompts():
    path = os.path.join(AGENT_DIR, "prompts_library.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("prompts", [])
    except Exception:
        return []


def find_deployed_sites():
    sites = []
    base = "sites_workspace"
    if not os.path.exists(base):
        return sites
    for name in sorted(os.listdir(base)):
        path = os.path.join(base, name)
        html = os.path.join(path, "index.html")
        if os.path.isdir(path) and os.path.exists(html):
            sites.append({"name": name, "path": path})
    return sites


class PanelHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        log(f"GET {path}")
        if path == "/":
            self.serve_home()
        elif path == "/api/agents":
            self.serve_agents_json()
        elif path == "/api/prompts":
            self.serve_prompts()
        elif path == "/api/sites":
            self.serve_sites_json()
        elif path == "/api/log":
            self.serve_log()
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Not found")

    def serve_home(self):
        agents = {a: agent_status(a) for a in AGENTS}
        prompts = load_prompts()
        sites = find_deployed_sites()
        template = render_template(agents=agents, prompts=prompts, sites=sites)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(template.encode("utf-8"))

    def serve_agents_json(self):
        agents = {a: agent_status(a) for a in AGENTS}
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(agents, ensure_ascii=False).encode("utf-8"))

    def serve_prompts(self):
        prompts = load_prompts()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"prompts": prompts}, ensure_ascii=False).encode("utf-8"))

    def serve_sites_json(self):
        sites = find_deployed_sites()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"sites": sites}, ensure_ascii=False).encode("utf-8"))

    def serve_log(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("\n".join(LOG_LINES).encode("utf-8"))

    def log_message(self, format, *args):
        pass


def render_template(agents, prompts, sites):
    agent_html = ""
    for a, info in agents.items():
        agent_html += f'<div class="agent-card"><h3>{a}</h3>'
        if info["run_exists"]:
            agent_html += f'<button class="btn-run" data-agent="{a}">Запуск</button>'
        else:
            agent_html += '<span class="status-missing">Нет run.py</span>'
        agent_html += "</div>"

    prompt_html = ""
    for p in prompts[:8]:
        prompt_html += f'<div class="prompt-card"><p>{p["prompt"]}</p></div>'

    site_html = ""
    for s in sites[:6]:
        site_html += f'<div class="site-card"><a href="https://ferid-agazade.github.io/{s["name"]}/" target="_blank">{s["name"]}</a> <button class="btn-copy" data-url="https://ferid-agazade.github.io/{s["name"]}/">Copy</button></div>'

    TEMPLATE = '''<!DOCTYPE html>
<html lang="az" style="margin:0;padding:0;font-family:'Inter','JetBrains Mono',sans-serif;background:#0B0F14;color:#F1F8F0;min-height:100vh">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{{--bg:#0B0F14;--card:#131922;--accent:#10B981;--text:#F1F8F0;--muted:#64748B}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font-family:'Inter',sans-serif}}
a{{color:var(--accent);text-decoration:none}}a:hover{{color:#84CC16}}
.container{{max-width:1200px;margin:0 auto;padding:20px}}
.header{{background:var(--card);padding:20px;border-radius:8px;margin-bottom:20px}}
.section{{background:var(--card);padding:20px;border-radius:8px;margin-bottom:20px}}
.agent-card{{margin-bottom:12px}}
.prompt-card{{margin-bottom:10px;padding:10px;background:#1e293b;border-radius:4px}}
.site-card{{margin-bottom:12px}}
.btn{{display:inline-block;padding:8px 16px;background:var(--accent);color:#000;border:none;border-radius:4px;font-family:'Inter',sans-serif;cursor:pointer}}
.btn-copy{{background:#06B6D4;padding:4px 8px;margin-left:8px;font-size:0.8em}}
.btn-run{{background:#F59E0B}}
.log{{background:#0f172a;padding:10px;margin-top:20px;border-radius:4px;max-height:300px;overflow:auto;font-family:'JetBrains Mono',monospace;font-size:12px;color:#94a3b8}}
@media(max-width:600px){{.container{{padding:10px}}}button{{width:100%;margin:4px 0}}}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>🏎️ Agent Army Control Panel</h1>
<p>Пульт управления 12 агентами · Порт 8787</p>
</div>

<div class="section">
<h2>12 Агентов</h2>
{agent_html}
</div>

<div class="section">
<h2>Готовые промпты (nişi Baku)</h2>
{prompt_html}
</div>

<div class="section">
<h2>Сайты-заказчики</h2>
{site_html}
</div>

<div class="section">
<h2>Свой промпт</h2>
<input type="text" id="customPrompt" placeholder="Введите промпт..." style="width:100%;padding:8px;margin:8px 0;border:1px solid var(--muted);background:#0f172a;color:var(--text);border-radius:4px">
<select id="agentSelect" style="width:100%;padding:8px;margin:8px 0;border:1px solid var(--muted);background:#0f172a;color:var(--text);border-radius:4px">
<option value="">-- Выберите агента низи --</option>
{options_html}
</select>
<button onclick="runCustom()" class="btn">Выполнить</button>
</div>

<div class="section">
<h2>Живой лог</h2>
<div class="log" id="logArea"></div>
</div>
</div>

<script>
function updateLogs(){fetch("/api/log").then(r=>r.text()).then(d=>{document.getElementById("logArea").innerText=d})}
setInterval(updateLogs,3000)
updateLogs()
document.querySelectorAll(".btn-run").forEach(b=>b.onclick=()=>{const a=b.dataset.agent;fetch(`/distribute?task=run+${a}`).then(()=>updateLogs())})
document.querySelectorAll(".btn-copy").forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.dataset.url)})
document.querySelector("#customPrompt").addEventListener("keypress",e=>{if(e.key==="Enter")runCustom()})
function runCustom(){const p=document.getElementById("customPrompt").value;const s=document.getElementById("agentSelect").value;if(!p||!s)return;fetch(`/distribute?task=custom+${s}+${encodeURIComponent(p)}`).then(()=>{document.getElementById("customPrompt").value="";updateLogs()})}
</script>
</body>
</html>'''

    options_html = "".join(f'<option value="{a}">{a}</option>' for a in AGENTS)

    html = TEMPLATE
    html = html.replace("{agent_html}", str(agent_html))
    html = html.replace("{prompt_html}", str(prompt_html))
    html = html.replace("{site_html}", str(site_html))
    html = html.replace("{options_html}", str(options_html))
    return html


def main():
    os.makedirs("logs", exist_ok=True)
    server = HTTPServer(("127.0.0.1", PORT), PanelHandler)
    log(f"Panel started on http://127.0.0.1:{PORT}")
    print(f"Panel started on http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

def _run_checked_and_notify(cmd, task_label):
    import subprocess, sys
    res = subprocess.run(cmd, cwd=str(Path(__file__).resolve().parent), capture_output=True, text=True, encoding="utf-8", errors="replace")
    notify = Path(__file__).resolve().parent / "scripts" / "notify_telegram.py"
    if res.returncode != 0:
        err_tail = (res.stderr or res.stdout or "Unknown error")[-400:]
        if notify.exists():
            subprocess.run([sys.executable, "-X", "utf8", str(notify), f"[FAIL] {task_label}: {err_tail}"])
        raise RuntimeError(err_tail)
    if notify.exists():
        subprocess.run([sys.executable, "-X", "utf8", str(notify), f"[OK] {task_label} ????????? ???????."])
    return res.stdout
