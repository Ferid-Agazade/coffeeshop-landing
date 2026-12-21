import json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
raw = sys.stdin.read() if not sys.stdin.isatty() else ""
msg = "Claude Code завершил задачу."
try:
    data = json.loads(raw) if raw.strip() else {}
    tail = (data.get("last_assistant_message") or "").strip()
    if tail:
        clean = " ".join(tail.split())
        msg = f"Claude Code: {clean[:350]}"
except Exception:
    pass

notify = ROOT / "scripts" / "notify_telegram.py"
if notify.exists():
    subprocess.run([sys.executable, "-X", "utf8", str(notify), msg], cwd=ROOT, check=False)
