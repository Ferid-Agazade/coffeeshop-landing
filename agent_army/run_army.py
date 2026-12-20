#!/usr/bin/env python3
"""Main orchestrator for the agent army system.

Connects to FreeLLMAPI at http://127.0.0.1:4789/v1 and Playwright for browser automation.
Accepts any task and coordinates the 12 autonomous agents.
Sends Telegram reports to Chat ID 1646307627 via bot/telegram_bridge.py.
"""

import json
import sys
import os
import subprocess
import time
import requests
from pathlib import Path

# FreeLLMAPI configuration
FREELLLMAPI_BASE = "http://127.0.0.1:4789/v1"
TELEGRAM_CHAT_ID = "1646307627"

# Agent roster
AGENT_ROSTER = {
    "orchestrator": "orchestrator",
    "watchdog_healer": "watchdog_healer",
    "baku_analyst": "baku_analyst",
    "prompt_engineer": "prompt_engineer",
    "screen_operator": "screen_operator",
    "frontend_builder": "frontend_builder",
    "trilingual_editor": "trilingual_editor",
    "visual_qa": "visual_qa",
    "github_deployer": "github_deployer",
    "faceless_director": "faceless_director",
    "lead_prospector": "lead_prospector",
    "telegram_courier": "telegram_courier"
}


def check_freellmapi():
    """Check if FreeLLMAPI is running."""
    try:
        resp = requests.get(f"{FREELLLMAPI_BASE}/health", timeout=5)
        return resp.status_code == 200
    except Exception:
        return False


def send_telegram_message(message):
    """Send a message via Telegram bridge."""
    try:
        bridge_path = Path("bot/telegram_bridge.py")
        if bridge_path.exists():
            result = subprocess.run(
                [sys.executable, str(bridge_path), "--send", f"chat_id={TELEGRAM_CHAT_ID}", f"message={message}"],
                capture_output=True, text=True, timeout=30
            )
            return result.returncode == 0
    except Exception as e:
        print(f"Telegram send error: {e}")
    return False


def run_agent(agent_name, task):
    """Run a specific agent with a task."""
    agent_dir = Path(f"agent_army/{agent_name}")
    if not agent_dir.exists():
        print(f"Agent {agent_name} directory not found")
        return False

    # Check if the agent has a run script
    run_script = agent_dir / "run.py"
    if run_script.exists():
        try:
            result = subprocess.run(
                [sys.executable, str(run_script), task],
                capture_output=True, text=True, timeout=120
            )
            print(f"[{agent_name}] stdout: {result.stdout[-500:] if len(result.stdout) > 500 else result.stdout}")
            print(f"[{agent_name}] stderr: {result.stderr[-500:] if len(result.stderr) > 500 else result.stderr}")
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            print(f"[{agent_name}] timeout after 120s")
            return False
    else:
        print(f"[{agent_name}] no run.py found")
    return False


def self_check():
    """Run self-check on all agents."""
    print("=" * 60)
    print("AGENT ARMY SELF-CHECK")
    print("=" * 60)

    # Check roster.json exists
    roster_path = Path("agent_army/roster.json")
    if roster_path.exists():
        print("[OK] roster.json exists")
    else:
        print("[FAIL] roster.json missing")

    # Check agent directories
    for agent in AGENT_ROSTER.keys():
        agent_dir = Path(f"agent_army/{agent}")
        if agent_dir.exists():
            run_script = agent_dir / "run.py"
            if run_script.exists():
                print(f"[OK] {agent}/run.py exists")
            else:
                print(f"[WARN] {agent}/run.py missing")
        else:
            print(f"[FAIL] {agent}/ directory missing")

    # Check scripts
    scripts_dir = Path("scripts")
    if scripts_dir.exists():
        notify_script = scripts_dir / "notify_telegram.py"
        if notify_script.exists():
            print("[OK] scripts/notify_telegram.py exists")
        else:
            print("[FAIL] scripts/notify_telegram.py missing")

    # Check deploy script
    deploy_script = Path("scripts/deploy_site.py")
    if deploy_script.exists():
        print("[OK] scripts/deploy_site.py exists")
    else:
        print("[FAIL] scripts/deploy_site.py missing")

    # Check bot/telegram_bridge.py
    bridge = Path("bot/telegram_bridge.py")
    if bridge.exists():
        print("[OK] bot/telegram_bridge.py exists")
    else:
        print("[WARN] bot/telegram_bridge.py missing")

    print("=" * 60)
    print("SELF-CHECK COMPLETE")
    print("=" * 60)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python run_army.py --self-check | --task \"task description\"")
        print("       python run_army.py --self-check    Run self-check only")
        print("       python run_army.py --task \"...\"    Run a task")
        sys.exit(1)

    arg = sys.argv[1]

    if arg == "--self-check":
        self_check()
    elif arg == "--task":
        if len(sys.argv) < 3:
            print("Error: --task requires a task description")
            sys.exit(1)
        task = " ".join(sys.argv[2:])
        print(f"Received task: {task}")

        # Check connectivity
        if not check_freellmapi():
            send_telegram_message("WARNING: FreeLLMAPI not available at http://127.0.0.1:4789/v1")

        # Self-check first
        self_check()

        # Distribute task to agents
        print("\nDistributing task to agent army...")
        for agent_name in AGENT_ROSTER.keys():
            print(f"  - Running {agent_name}...")
            run_agent(agent_name, task)

        # Send completion report
        send_telegram_message(f"Agent army task completed: {task}")
    else:
        print(f"Unknown argument: {arg}")
        sys.exit(1)


if __name__ == "__main__":
    main()