import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

def load_env():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        print(".env file not found, proceeding without environment variables", file=sys.stderr)
        return
    for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v

def send_msg(text: str) -> bool:
    load_env()
    token = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TG_BOT_TOKEN") or os.getenv("BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID") or os.getenv("TG_CHAT_ID") or "1646307627"
    if not token:
        print("Missing TELEGRAM_BOT_TOKEN in .env", file=sys.stderr)
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text[:4000]}, ensure_ascii=False).encode("utf-8")
    for attempt in range(1, 4):
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
                if data.get("ok"):
                    return True
        except Exception as e:
            if attempt == 3:
                print(f"Telegram error: {e}", file=sys.stderr)
            time.sleep(attempt)
    return False

if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]).strip() or "Отчёт проекта (пустое сообщение)"
    sys.exit(0 if send_msg(msg) else 1)