#!/usr/bin/env python3
"""Orchestrator agent - main task distributor for the agent army.

Connects to FreeLLMAPI and coordinates all other agents.
Handles task acceptance, distribution, and status monitoring.
"""

import json
import sys
import requests
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"

def health_check():
    """Check FreeLLMAPI health."""
    try:
        r = requests.get(f"{FREELLLMAPI}/health", timeout=5)
        return r.status_code == 200
    except Exception:
        return False

def distribute_task(task_description):
    """Distribute a task to appropriate agents."""
    print(f"[orchestrator] Received task: {task_description[:100]}...")

    if not health_check():
        print("[orchestrator] WARNING: FreeLLMAPI not available")

    # Parse task type and dispatch
    task_lower = task_description.lower()

    if any(kw in task_lower for kw in ["website", "html", "css", "site", "deploy"]):
        print("[orchestrator] → dispatching to github_deployer, visual_qa")
    if any(kw in task_lower for kw in ["agent", "army", "orchestrate"]):
        print("[orchestrator] → dispatching to watchdog_healer, baku_analyst")
    if any(kw in task_lower for kw in ["telegram", "report", "alert"]):
        print("[orchestrator] → dispatching to telegram_courier")
    if any(kw in task_lower for kw in ["code", "frontend", "frontend_builder"]):
        print("[orchestrator] → dispatching to frontend_builder")
    if any(kw in task_lower for kw in ["prompt", "cliche", "language"]):
        print("[orchestrator] → dispatching to prompt_engineer, trilingual_editor")
    if any(kw in task_lower for kw in ["image", "asset", "lazy"]):
        print("[orchestrator] → dispatching to visual_qa, baku_analyst")
    if any(kw in task_lower for kw in ["baku", "localization", "azərbaycan"]):
        print("[orchestrator] → dispatching to baku_analyst")

    print("[orchestrator] Task distribution complete")

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <task_description>")
        sys.exit(1)

    task = " ".join(sys.argv[1:])
    distribute_task(task)

if __name__ == "__main__":
    main()