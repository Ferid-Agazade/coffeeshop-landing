import glob, json, os, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_CHAT_ID = "1646307627"
OFFSET_FILE = ROOT / "agent_army" / "tg_offset.txt"

def load_env():
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        os.environ.setdefault(k.lstrip("\ufeff").strip(), v.strip().strip('"').strip("'"))

def get_token():
    raw = (
        os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv("TG_BOT_TOKEN")
        or os.getenv("BOT_TOKEN")
        or ""
    ).removeprefix("bot").strip()
    return raw

def api_call(token, method, payload=None, timeout=35):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def send_msg(token, chat_id, text):
    for i in range(0, len(text), 3900):
        api_call(token, "sendMessage", {"chat_id": chat_id, "text": text[i:i+3900]}, timeout=20)

def latest_reports(limit=5):
    files = sorted(
        glob.glob(str(ROOT / "agent_army" / "reports" / "*_20*.json")),
        key=os.path.getmtime,
        reverse=True,
    )
    return [Path(p).name for p in files[:limit]]

def run_task(prompt):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    pipeline = ROOT / "run_pipeline.py"
    if pipeline.exists():
        cmd = [sys.executable, "-X", "utf8", str(pipeline), prompt]
    else:
        cmd = [sys.executable, "-X", "utf8", "-m", "agent_army.orchestrator", "--prompt", prompt]
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    tail = (out or err or "Готово без вывода")[-1200:]
    return p.returncode, tail

def main():
    load_env()
    token = get_token()
    if not token:
        raise SystemExit("Missing Telegram token in .env")
    offset = int(OFFSET_FILE.read_text().strip()) if OFFSET_FILE.exists() else 0
    send_msg(token, ALLOWED_CHAT_ID, "Мост агентов запущен. Пишите задачу или /status, /agents, /run <текст>.")
    while True:
        try:
            res = api_call(token, "getUpdates", {"offset": offset, "timeout": 25}, timeout=35)
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                OFFSET_FILE.parent.mkdir(parents=True, exist_ok=True)
                OFFSET_FILE.write_text(str(offset), encoding="utf-8")
                msg = upd.get("message") or {}
                chat_id = str((msg.get("chat") or {}).get("id", ""))
                text = (msg.get("text") or "").strip()
                if chat_id != ALLOWED_CHAT_ID or not text:
                    continue
                if text == "/status":
                    rep = "\n".join(latest_reports(6)) or "Отчётов пока нет"
                    send_msg(token, chat_id, f"Последние отчёты:\n{rep}")
                elif text == "/agents":
                    agents = sorted(p.name for p in (ROOT / "agent_army").glob("agent_*.py"))
                    send_msg(token, chat_id, "Агенты:\n" + ("\n".join(agents) or "не найдены"))
                else:
                    prompt = text[5:].strip() if text.startswith("/run ") else text
                    send_msg(token, chat_id, f"Принял, запускаю: {prompt[:200]}")
                    rc, tail = run_task(prompt)
                    send_msg(token, chat_id, f"Завершено (rc={rc}):\n{tail}")
        except Exception as e:
            print("Bridge loop error:", e, file=sys.stderr)
            time.sleep(5)

if __name__ == "__main__":
    main()
