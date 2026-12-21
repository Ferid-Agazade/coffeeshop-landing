import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFSET_FILE = ROOT / "agent_army" / "team_bridge_offset.txt"

ROLE_MAP = {
    "сменщик": "agent_army.agent_08_bot_watchdog",
    "сайт": "agent_army.agent_03_seo_lang",
    "лендинг": "agent_army.agent_03_seo_lang",
    "дизайн": "agent_army.agent_10_anti_ai",
    "контент": "scripts/reels_factory.py",
    "рилс": "scripts/reels_factory.py",
    "деплой": "scripts/deploy_site.py",
    "гит": "scripts/deploy_site.py",
}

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
    return (
        os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv("TG_BOT_TOKEN")
        or os.getenv("BOT_TOKEN")
        or ""
    ).removeprefix("bot").strip()

def api_call(token, method, payload=None, timeout=35):
    url = f"https://api.telegram.org/bot{token}/{method}"
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json; charset=utf-8"} if data else {}
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def reply(token, chat_id, thread_id, text):
    payload = {"chat_id": chat_id, "text": text[:3900]}
    if thread_id:
        payload["message_thread_id"] = thread_id
    api_call(token, "sendMessage", payload, timeout=20)

def split_tasks(text: str):
    parts = [p.strip() for p in re.split(r"[.;\n]+", text) if p.strip()]
    tasks = []
    for part in parts:
        low = part.lower()
        matched = [target for kw, target in ROLE_MAP.items() if kw in low]
        tasks.append((part, matched or ["orchestrator"]))
    return tasks

def transcribe_voice(token, voice_obj) -> str:
    # Подключите ваш STT-провайдер (например, Groq/Whisper) по file_id при необходимости
    file_id = voice_obj.get("file_id", "")
    info = api_call(token, "getFile", {"file_id": file_id}, timeout=20)
    file_path = (info.get("result") or {}).get("file_path", "")
    return f"[Голосовое получено: {file_path or file_id}. Подключите STT для авторасшифровки.]"

def main():
    load_env()
    token = get_token()
    if not token:
        raise SystemExit("Нет токена Telegram в .env")
    allowed_chat = os.getenv("TELEGRAM_CHAT_ID") or "1646307627"
    offset = int(OFFSET_FILE.read_text().strip()) if OFFSET_FILE.exists() else 0

    while True:
        try:
            res = api_call(token, "getUpdates", {"offset": offset, "timeout": 25}, timeout=35)
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                OFFSET_FILE.parent.mkdir(parents=True, exist_ok=True)
                OFFSET_FILE.write_text(str(offset), encoding="utf-8")

                msg = upd.get("message") or {}
                chat_id = str((msg.get("chat") or {}).get("id", ""))
                if chat_id != str(allowed_chat):
                    continue
                thread_id = msg.get("message_thread_id")
                text = (msg.get("text") or "").strip()
                if not text and msg.get("voice"):
                    text = transcribe_voice(token, msg["voice"])
                if not text:
                    continue

                tasks = split_tasks(text)
                summary = "\n".join(f"• {t} -> {', '.join(r)}" for t, r in tasks)
                reply(token, chat_id, thread_id, f"Принял в работу:\n{summary}")

                pipeline = ROOT / "run_pipeline.py"
                if pipeline.exists():
                    env = os.environ.copy()
                    env["PYTHONPATH"] = str(ROOT)
                    p = subprocess.run(
                        [sys.executable, "-X", "utf8", str(pipeline), text],
                        cwd=ROOT, env=env, capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=300,
                    )
                    out = (p.stdout or p.stderr or "Готово").strip()[-1200:]
                    reply(token, chat_id, thread_id, f"Итог (rc={p.returncode}):\n{out}")
        except Exception as e:
            print("Bridge error:", e, file=sys.stderr)
            time.sleep(5)

if __name__ == "__main__":
    main()
