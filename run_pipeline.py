import glob, json, os, subprocess, sys
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent
prompt = " ".join(sys.argv[1:]).strip()
inbox = root / "agent_army" / "inbox_prompt.txt"
if not prompt and inbox.exists():
    prompt = inbox.read_text(encoding="utf-8-sig", errors="ignore").strip()
if not prompt:
    prompt = "audit all sites"

env = os.environ.copy()
env["PYTHONPATH"] = str(root)

log_lines = [f"Prompt: {prompt}", f"Started: {datetime.now().isoformat(timespec='seconds')}"]

# 1. Запуск аудита всех ниш через скрипт scripts/audit_landing.py (опционально)
audit_script = root / "scripts" / "audit_landing.py"
if audit_script.exists():
    try:
        r = subprocess.run(
            [sys.executable, "-X", "utf8", str(audit_script)],
            cwd=root, env=env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=120,
        )
        log_lines.append(f"AUDIT rc={r.returncode}")
        if r.stdout.strip():
            log_lines.append(r.stdout.strip()[-2000:])
        if r.returncode != 0 and r.stderr.strip():
            log_lines.append("AUDIT STDERR: " + r.stderr.strip()[-1500:])
    except Exception as e:
        log_lines.append(f"AUDIT failed: {e}")
else:
    log_lines.append("AUDIT skipped (script not found)")

# 2. Запуск агентской армии через orchestrator (опционально)
try:
    result = subprocess.run(
        [sys.executable, "-m", "agent_army.orchestrator", "all", "--act", "--notify"],
        capture_output=True, text=True, timeout=120, cwd=str(root), env=env,
    )
    output = result.stdout + "\n" + result.stderr
    log_lines.append(f"ORCHESTRATOR rc={result.returncode}")
    if output.strip():
        log_lines.append(output.strip()[-2000:])
except Exception as e:
    log_lines.append(f"ORCHESTRATOR failed: {e}")

# 3. Сбор имён свежих отчётов через glob (*_20*.json)
reports = sorted(
    glob.glob(str(root / "**" / "*_20*.json"), recursive=True),
    key=os.path.getmtime, reverse=True,
)
report_names = [Path(p).name for p in reports[:20]]
log_lines.append(f"Fresh reports: {', '.join(report_names) if report_names else 'none'}")

summary = f"Pipeline done | {prompt[:120]}"
print(summary)

notify = root / "scripts" / "notify_telegram.py"
try:
    if notify.exists() and notify.is_file():
        subprocess.run(
            [sys.executable, str(notify), summary], cwd=root, env=env, check=False,
        )
except (ModuleNotFoundError, FileNotFoundError, OSError):
    pass
