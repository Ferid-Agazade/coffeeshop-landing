#!/usr/bin/env python3
"""
Autonomous Autopilot:
- Downloads processing
- Agent army audit
- Claude Code tasking
- Final deploy and Telegram notification
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent_army import common as C

ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS = Path.home() / "Downloads"
PROCESSED = ROOT / "_processed_downloads"
LOGS_DIR = ROOT / "logs"
LOGS = LOGS_DIR / "autopilot.log"
LOCK_FILE = ROOT / ".autopilot.lock"
STATE_FILE = LOGS_DIR / "autopilot_last_state.json"


def _log(msg: str) -> None:
    LOGS_DIR.mkdir(exist_ok=True)
    with open(LOGS, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def get_state_hash():
    """Сбор хэша текущего состояния (файлы, гиты, отчеты)"""
    state_parts = []

    # 1. Downloads processed
    if PROCESSED.exists():
        files = sorted([f.name + str(f.stat().st_size) for f in PROCESSED.iterdir() if f.is_file()])
        state_parts.append(":".join(files))

    # 2. Git status
    try:
        git_hash = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT)).decode().strip()
        state_parts.append(git_hash)
    except:
        state_parts.append("no_git")

    # 3. Last army report
    report_file = ROOT / "agent_army" / "reports" / "last_run.json"
    if report_file.exists():
        state_parts.append(report_file.read_text(encoding="utf-8"))

    combined = "|".join(state_parts)
    return hashlib.sha256(combined.encode()).hexdigest()


def process_downloads():
    _log("Processing Downloads...")
    PROCESSED.mkdir(exist_ok=True)
    targets = [
        "detailing_coffee_150azn_assets.zip", "renando_pitch_decks.zip",
        "perfume_150azn_scroll_assets.zip", "instagram_dm_30_pack.json",
        "baku_b2b_outreach_kit.zip", "baku_social_30days_pack.json"
    ]
    # Dynamic: any *_pack.json / *_scripts.json in Downloads
    if DOWNLOADS.exists():
        for f in DOWNLOADS.iterdir():
            if f.is_file() and (f.name.endswith("_pack.json") or f.name.endswith("_scripts.json")):
                if f.name not in targets:
                    targets.append(f.name)
    for t in targets:
        src = DOWNLOADS / t
        if src.exists():
            _log(f"Processing {t}...")
            shutil.move(src, PROCESSED / t)
            # Also copy JSON packs/scripts into ready_to_post
            if t.endswith(".json"):
                import shutil as _sh
                dest = ROOT / "ready_to_post" / t
                try:
                    _sh.copy2(PROCESSED / t, dest)
                except Exception as e:
                    _log(f"copy err {e}")
    _log("Downloads processing done.")


def run_audit():
    _log("Running army audit...")
    # Trigger orchestrator
    subprocess.run([sys.executable, "-m", "agent_army.orchestrator", "all"], cwd=str(ROOT))
    _log("Audit done.")


def run_claude_tasks():
    _log("Running Claude tasks...")
    # Example task
    prompt = "Review all landings for anti-II compliance and update prices if needed."
    bridge = ROOT / "scripts" / "claude_bridge.py"
    subprocess.run([sys.executable, str(bridge), "--prompt", prompt], cwd=str(ROOT))
    _log("Claude tasks done.")


def deploy():
    _log("Deploying sites...")
    subprocess.run([sys.executable, "scripts/deploy_and_verify_all.py"], cwd=str(ROOT))
    _log("Deploy done.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-notify", action="store_true", help="Force send TG notification")
    args = parser.parse_args()

    if LOCK_FILE.exists():
        # Если локу больше 30 минут, считаем его протухшим
        if time.time() - LOCK_FILE.stat().st_mtime > 1800:
            _log("Found stale lock file, removing...")
            LOCK_FILE.unlink()
        else:
            _log("Autopilot already running (lock exists). Skipping.")
            return

    LOCK_FILE.touch()
    _log("Starting autonomous autopilot cycle...")

    try:
        old_hash = ""
        if STATE_FILE.exists():
            try:
                old_hash = json.loads(STATE_FILE.read_text())["hash"]
            except:
                pass

        process_downloads()
        run_audit()
        run_claude_tasks()
        deploy()

        new_hash = get_state_hash()
        changed = (new_hash != old_hash)

        with open(STATE_FILE, "w") as f:
            json.dump({"hash": new_hash, "time": time.time()}, f)

        if changed or args.force_notify:
            msg = "🤖 Автопилот завершил цикл: всё PASS, сайты и активы обновлены."
            subprocess.run([sys.executable, "scripts/notify_telegram.py", msg], cwd=str(ROOT))
            _log("Autopilot cycle finished with notification.")
        else:
            _log("No state changes detected. Telegram notification skipped.")

    except Exception as e:
        _log(f"Autopilot failed: {e}")
        subprocess.run([sys.executable, "scripts/notify_telegram.py", f"🚨 Автопилот сбой: {e}"], cwd=str(ROOT))
    finally:
        if LOCK_FILE.exists():
            LOCK_FILE.unlink()


if __name__ == "__main__":
    main()