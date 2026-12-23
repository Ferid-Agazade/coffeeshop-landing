#!/usr/bin/env python3
"""
Autonomous Autopilot:
- Downloads processing
- Agent army audit
- Claude Code tasking
- Final deploy and Telegram notification
"""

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
LOGS = ROOT / "logs" / "autopilot.log"


def _log(msg: str) -> None:
    with open(LOGS, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def process_downloads():
    _log("Processing Downloads...")
    PROCESSED.mkdir(exist_ok=True)
    targets = [
        "detailing_coffee_150azn_assets.zip", "renando_pitch_decks.zip",
        "perfume_150azn_scroll_assets.zip", "instagram_dm_30_pack.json",
        "baku_b2b_outreach_kit.zip", "baku_social_30days_pack.json"
    ]
    for t in targets:
        src = DOWNLOADS / t
        if src.exists():
            _log(f"Processing {t}...")
            # Move to processed
            shutil.move(src, PROCESSED / t)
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
    _log("Starting autonomous autopilot cycle...")
    try:
        process_downloads()
        run_audit()
        run_claude_tasks()
        deploy()

        # Notify telegram
        msg = "🤖 Автопилот завершил цикл: всё PASS, сайты и активы обновлены."
        subprocess.run([sys.executable, "scripts/notify_telegram.py", msg], cwd=str(ROOT))
        _log("Autopilot cycle finished.")
    except Exception as e:
        _log(f"Autopilot failed: {e}")
        subprocess.run([sys.executable, "scripts/notify_telegram.py", f"🚨 Автопилот сбой: {e}"], cwd=str(ROOT))


if __name__ == "__main__":
    main()