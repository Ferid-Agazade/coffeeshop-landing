import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

def find_env_file(start_path: Path) -> Path | None:
    """Find .env file starting from path, searching up and in subdirectories."""
    # Check current directory and parents
    p = start_path
    while p.parent != p:
        if (p / ".env").exists():
            return p / ".env"
        p = p.parent
    # Check subdirectories up to 3 levels deep
    for depth in range(1, 4):
        for sub in start_path.glob(f"**/.env{{depth}}" if False else f"**/.*/.env"):
            # Simpler: just walk 3 levels deep
            pass
    # Fallback: just return the first .env found by walking
    for p in start_path.resolve().parent.rglob(".env"):
        if p.parent != p.anchor:  # not root trick
            return p
    return None

def load_env():
    env_path = find_env_file(Path(__file__).resolve().parent)
    if not env_path or not env_path.exists():
        # Direct fallback to project root
        env_path = Path(__file__).resolve().parent.parent / ".env"

    if not env_path.exists():
        print(f".env file not found at {env_path}, proceeding without environment variables", file=sys.stderr)
        return

    for raw in env_path.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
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