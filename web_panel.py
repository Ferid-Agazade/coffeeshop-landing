import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import traceback

ROOT = Path(__file__).resolve().parent
ARMY_DIR = ROOT / "agent_army"
PROMPTS_FILE = ARMY_DIR / "prompts_library.json"
NOTIFY_SCRIPT = ROOT / "scripts" / "notify_telegram.py"

AGENTS = [
    "orchestrator",
    "watchdog_healer",
    "baku_analyst",
    "prompt_engineer",
    "frontend_builder",
    "github_deployer",
    "lead_prospector",
    "analytics_agent",
    "video_agent",
    "copywriter_agent",
    "qa_agent",
    "crm_agent",
]

JOBS = {}
LOCK = threading.Lock()
LOGS = ["[init] Пульт готов к работе на 127.0.0.1:8787"]

def append_log(msg: str):
    ts = time.strftime("%H:%M:%S")
    with LOCK:
        LOGS.append(f"[{ts}] {msg}")
        if len(LOGS) > 200:
            del LOGS[:len(LOGS) - 200]

def find_latest_report(agent: str):
    patterns = [f"*{agent}*_20*.json", f"{agent}_*.json"]
    files = []
    for pat in patterns:
        files.extend(ARMY_DIR.rglob(pat))
    files = [f for f in files if f.is_file()]
    if not files:
        return None
    latest = max(files, key=lambda p: p.stat().st_mtime)
    return {
        "name": latest.name,
        "updated": time.strftime("%d.%m %H:%M", time.localtime(latest.stat().st_mtime)),
    }

def load_prompts():
    if not PROMPTS_FILE.exists():
        return []
    try:
        data = json.loads(PROMPTS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("prompts"), list):
            return data["prompts"]
    except Exception as e:
        append_log(f"[warn] Ошибка чтения prompts_library.json: {e}")
    return []

def send_telegram(text: str):
    if not NOTIFY_SCRIPT.exists():
        append_log("[warn] scripts/notify_telegram.py не найден")
        return
    try:
        res = subprocess.run(
            [sys.executable, "-X", "utf8", str(NOTIFY_SCRIPT), text],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if res.returncode == 0:
            append_log("[tg] Отчёт отправлен в Telegram")
        else:
            append_log(f"[tg-err] {(res.stderr or res.stdout).strip()[:200]}")
    except Exception as e:
        append_log(f"[tg-err] {e}")

def run_agent_job(agent: str, custom_prompt: str = ""):
    with LOCK:
        JOBS[agent] = {"status": "running", "code": None, "note": "Выполняется..."}
    append_log(f"[start] Агент {agent}" + (" + свой промт" if custom_prompt else ""))

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    if custom_prompt:
        env["CUSTOM_PROMPT"] = custom_prompt

    module_path = ARMY_DIR / f"{agent}.py"
    if module_path.exists():
        cmd = [sys.executable, "-X", "utf8", str(module_path)]
        if custom_prompt:
            cmd.extend(["--prompt", custom_prompt])
    else:
        cmd = [sys.executable, "-X", "utf8", "-m", "agent_army.orchestrator.run", "--agent", agent]
        if custom_prompt:
            cmd.extend(["--prompt", custom_prompt])

    try:
        res = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
        )
        ok = res.returncode == 0
        tail = (res.stderr or res.stdout or "").strip().splitlines()
        last_line = tail[-1][:180] if tail else ("Готово" if ok else "Ошибка без вывода")
        with LOCK:
            JOBS[agent] = {"status": "ok" if ok else "fail", "code": res.returncode, "note": last_line}
        append_log(f"[{'ok' if ok else 'fail'}] {agent} (code={res.returncode}): {last_line}")
        send_telegram(f"{'OK' if ok else 'FAIL'} {agent}: {last_line}")
        # Log errors to web_panel_err.log
        if res.returncode != 0:
            err_msg = f"[{time.strftime('%H:%M:%S')}] Agent {agent} failed with code {res.returncode}: {last_line}"
            try:
                with open(ROOT / "web_panel_err.log", "a", encoding="utf-8") as f:
                    f.write(err_msg + "\n")
            except Exception:
                pass
    except Exception as e:
        with LOCK:
            JOBS[agent] = {"status": "fail", "code": -1, "note": str(e)[:180]}
        append_log(f"[fail] {agent}: {e}")
        send_telegram(f"FAIL {agent}: {e}")
        # Log to error log
        try:
            with open(ROOT / "web_panel_err.log", "a", encoding="utf-8") as f:
                f.write(f"[{time.strftime('%H:%M:%S')}] Agent {agent} exception: {e}\n")
        except Exception:
            pass

HTML_PAGE = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Пульт агентов — Баку</title>
<style>
  :root {
    --bg: #0b0d12;
    --panel: #131722;
    --panel-2: #191f2e;
    --line: #262e42;
    --text: #eef2f7;
    --muted: #9aa6b8;
    --accent: #4f8cff;
    --accent-2: #22c55e;
    --warn: #f59e0b;
    --err: #ef4444;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
  }
  .layout {
    max-width: 1240px;
    margin: 0 auto;
    padding: 24px;
    display: grid;
    gap: 20px;
  }
  .topbar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 18px 22px;
  }
  .title { font-size: 20px; font-weight: 700; margin: 0; }
  .subtitle { color: var(--muted); font-size: 13px; margin-top: 4px; }
  .actions { display: flex; flex-wrap: wrap; gap: 10px; }
  button, a.btn {
    border: 1px solid var(--line);
    background: var(--panel-2);
    color: var(--text);
    padding: 10px 14px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    transition: 0.15s ease;
  }
  button:hover, a.btn:hover { border-color: var(--accent); transform: translateY(-1px); }
  button.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
  .grid-2 {
    display: grid;
    grid-template-columns: 1.2fr 0.8fr;
    gap: 20px;
  }
  @media (max-width: 960px) { .grid-2 { grid-template-columns: 1fr; } }
  .card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 18px 20px;
  }
  .card h2 { margin: 0 0 12px; font-size: 15px; }
  label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 6px; }
  select, textarea, input {
    width: 100%;
    background: var(--bg);
    color: var(--text);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 10px 12px;
    font-size: 13px;
    font-family: inherit;
  }
  textarea { min-height: 112px; resize: vertical; }
  .row { display: flex; gap: 10px; margin-top: 10px; align-items: center; flex-wrap: wrap; }
  .agents-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 12px;
  }
  .agent {
    background: var(--panel-2);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
  }
  .agent-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .agent-name { font-weight: 700; font-size: 14px; }
  .badge {
    font-size: 11px;
    padding: 3px 8px;
    border-radius: 999px;
    background: #1f2738;
    color: var(--muted);
  }
  .badge.running { background: rgba(245,158,11,0.18); color: #fcd34d; }
  .badge.ok { background: rgba(34,197,94,0.18); color: #86efac; }
  .badge.fail { background: rgba(239,68,68,0.18); color: #fca5a5; }
  .meta { font-size: 12px; color: var(--muted); line-height: 1.4; word-break: break-word; }
  .logs {
    background: var(--bg);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 12px;
    font-family: Consolas, monospace;
    font-size: 12px;
    line-height: 1.5;
    max-height: 260px;
    overflow: auto;
    white-space: pre-wrap;
  }
</style>
</head>
<body>
<div class="layout">
  <div class="topbar">
    <div>
      <h1 class="title">Пульт управления агентами</h1>
      <div class="subtitle" id="summary">127.0.0.1:8787 · Загрузка статуса...</div>
    </div>
    <div class="actions">
      <button class="primary" onclick="runAll()">Запустить всех 12</button>
      <button onclick="sendTgSummary()">Отчёт в Telegram</button>
      <a class="btn" href="/leads" target="_blank">База клиентов</a>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Свой промт (на русском)</h2>
      <label for="targetAgent">Куда отправить задачу</label>
      <select id="targetAgent"></select>
      <label for="customPrompt" style="margin-top:10px;">Текст промта</label>
      <textarea id="customPrompt" placeholder="Например: Сделай оффер и WhatsApp-сообщение для клиники косметологии в центре Баку, тариф 60 AZN."></textarea>
      <div class="row">
        <button class="primary" onclick="runCustom()">Отправить и запустить</button>
        <button onclick="clearPrompt()">Очистить</button>
      </div>
    </div>

    <div class="card">
      <h2>Библиотека промтов</h2>
      <label for="promptSelect">Выберите готовый промт из prompts_library.json</label>
      <select id="promptSelect" onchange="applyLibraryPrompt()"></select>
      <div class="meta" id="promptInfo" style="margin-top:10px;">Промты не загружены</div>
      <div class="row">
        <button onclick="applyLibraryPrompt()">Подставить в поле слева</button>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>12 агентов</h2>
    <div class="agents-grid" id="agentsGrid"></div>
  </div>

  <div class="card">
    <h2>Живой лог</h2>
    <div class="logs" id="logsBox"></div>
  </div>
</div>

<script>
let libraryData = [];

async function loadState() {
  const res = await fetch('/api/state', { cache: 'no-store' });
  const data = await res.json();

  const sel = document.getElementById('targetAgent');
  if (!sel.options.length) {
    data.agents.forEach(a => {
      const opt = document.createElement('option');
      opt.value = a.name;
      opt.textContent = a.name;
      sel.appendChild(opt);
    });
  }

  libraryData = data.prompts || [];
  const pSel = document.getElementById('promptSelect');
  if (pSel.options.length !== libraryData.length + 1) {
    pSel.innerHTML = '<option value="">— Выберите промт —</option>';
    libraryData.forEach((p, idx) => {
      const opt = document.createElement('option');
      opt.value = idx;
      const title = p.title || p.name || p.niche || `Промт #${idx + 1}`;
      opt.textContent = `${idx + 1}. ${title}`;
      pSel.appendChild(opt);
    });
  }

  // Add gallery button to actions - redirect to leads page (clients gallery)
  const galleryBtn = document.querySelector('.actions a[href="/leads"]');
  if (galleryBtn) {
    galleryBtn.textContent = 'Витрина клиентов';
    galleryBtn.style.background = 'var(--accent)';
    galleryBtn.style.color = '#fff';
  }
  }

  const runningCount = data.agents.filter(a => a.status === 'running').length;
  document.getElementById('summary').textContent =
    `127.0.0.1:8787 · Промтов в базе: ${libraryData.length} · Активно: ${runningCount}`;

  const grid = document.getElementById('agentsGrid');
  grid.innerHTML = '';
  data.agents.forEach(a => {
    const el = document.createElement('div');
    el.className = 'agent';
    const badgeClass = a.status === 'running' ? 'running' : a.status === 'ok' ? 'ok' : a.status === 'fail' ? 'fail' : '';
    const reportText = a.latest_report ? `${a.latest_report.name} (${a.latest_report.updated})` : 'Отчётов пока нет';
    el.innerHTML = `
      <div>
        <div class="agent-top">
          <span class="agent-name">${a.name}</span>
          <span class="badge ${badgeClass}">${a.status}</span>
        </div>
        <div class="meta" style="margin-top:8px;">${a.note || 'Ожидает запуска'}</div>
        <div class="meta" style="margin-top:4px;">${reportText}</div>
      </div>
      <div class="row" style="margin-top:4px;">
        <button onclick="runAgent('${a.name}')">Запустить</button>
      </div>
    `;
    grid.appendChild(el);
  });

  document.getElementById('logsBox').textContent = (data.logs || []).join('\n');
}

function applyLibraryPrompt() {
  const idx = document.getElementById('promptSelect').value;
  if (idx === '') return;
  const item = libraryData[Number(idx)];
  if (!item) return;
  const text = item.prompt || item.text || JSON.stringify(item, null, 2);
  document.getElementById('customPrompt').value = text;
  document.getElementById('promptInfo').textContent =
    `Ниша: ${item.niche || '—'} · Язык: ${item.lang || 'RU/AZ'}`;
}

function clearPrompt() {
  document.getElementById('customPrompt').value = '';
}

async function runAgent(agent, promptText = '') {
  await fetch('/api/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ agent, prompt: promptText }),
  });
  setTimeout(loadState, 300);
}

async function runCustom() {
  const agent = document.getElementById('targetAgent').value || 'orchestrator';
  const promptText = document.getElementById('customPrompt').value.trim();
  if (!promptText) {
    alert('Введите текст промта на русском.');
    return;
  }
  await runAgent(agent, promptText);
}

async function runAll() {
  await fetch('/api/run_all', { method: 'POST' });
  setTimeout(loadState, 300);
}

async function sendTgSummary() {
  await fetch('/api/tg', { method: 'POST' });
  setTimeout(loadState, 500);
}

loadState();
setInterval(loadState, 2500);
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send_json(self, obj, code=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/state":
            with LOCK:
                agents_payload = []
                for name in AGENTS:
                    job = JOBS.get(name, {"status": "idle", "code": None, "note": "Ожидает запуска"})
                    agents_payload.append({
                        "name": name,
                        "status": job["status"],
                        "code": job["code"],
                        "note": job["note"],
                        "latest_report": find_latest_report(name),
                    })
                payload = {
                    "agents": agents_payload,
                    "prompts": load_prompts(),
                    "logs": list(LOGS),
                }
            self._send_json(payload)
            return

        if self.path == "/leads":
            csv_path = ROOT / "baku-leads.csv"
            rows = csv_path.read_text(encoding="utf-8", errors="replace") if csv_path.exists() else "Файл baku-leads.csv не найден"
            html = f"<!doctype html><meta charset='utf-8'><body style='background:#0b0d12;color:#eef2f7;font-family:monospace;padding:24px'><h2>baku-leads.csv</h2><pre>{rows}</pre></body>"
            raw = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(raw)
            return

        raw = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length).decode("utf-8", errors="replace") if length else "{}"
        try:
            data = json.loads(body) if body.strip() else {}
        except Exception:
            data = {}

        if self.path == "/api/run":
            agent = data.get("agent") or "orchestrator"
            prompt_text = (data.get("prompt") or "").strip()
            threading.Thread(target=run_agent_job, args=(agent, prompt_text), daemon=True).start()
            self._send_json({"ok": True, "agent": agent})
            return

        if self.path == "/api/run_all":
            def _all():
                for a in AGENTS:
                    run_agent_job(a, "")
            threading.Thread(target=_all, daemon=True).start()
            self._send_json({"ok": True})
            return

        if self.path == "/api/tg":
            threading.Thread(target=send_telegram, args=("Пульт 8787: запрос ручного отчёта",), daemon=True).start()
            self._send_json({"ok": True})
            return

        self._send_json({"ok": False, "error": "unknown endpoint"}, 404)

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8787), Handler)
    server.serve_forever()