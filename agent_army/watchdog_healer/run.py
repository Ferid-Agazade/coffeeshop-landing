#!/usr/bin/env python3
"""Watchdog Healer agent - monitors agent health and ensures system stability.

Responsibilities:
- Health checks on all agents
- Auto-restart of failed agents
- Error recovery and system stability monitoring
"""

import json
import sys
import time
import requests
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
AGENT_STATUSES = {}

def check_agent_health(agent_name):
    """Check if a specific agent is healthy."""
    try:
        r = requests.get(f"{FREELLLMAPI}/agents/{agent_name}/health", timeout=5)
        if r.status_code == 200:
            AGENT_STATUSES[agent_name] = r.json()
            return True
    except Exception:
        pass
    AGENT_STATUSES[agent_name] = {"status": "unavailable", "last_seen": time.time()}
    return False

def health_monitor_cycle():
    """Run one cycle of health monitoring."""
    agents = [
        "orchestrator", "watchdog_healer", "baku_analyst",
        "prompt_engineer", "screen_operator", "frontend_builder",
        "trilingual_editor", "visual_qa", "github_deployer",
        "faceless_director", "lead_prospector", "telegram_courier"
    ]

    print("[watchdog_healer] Starting health monitoring cycle...")

    for agent in agents:
        healthy = check_agent_health(agent)
        status = AGENT_STATUSES[agent].get("status", "unknown")
        print(f"  [watchdog] {agent}: {status}")

    # Check for failed agents and attempt restart
    failed = [a for a, s in AGENT_STATUSES.items() if s.get("status") not in ("healthy", "available")]
    if failed:
        print(f"[watchdog_healer] {len(failed)} agent(s) unhealthy: {failed}")
        # Attempt auto-restart logic
        for agent in failed:
            print(f"[watchdog_healer] Attempting restart of {agent}...")
            # Restart logic would go here

    return AGENT_STATUSES

def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <monitoring_cycle|status>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "status":
        # Print current statuses
        print("[watchdog_healer] Current agent statuses:")
        for agent, status in AGENT_STATUSES.items():
            print(f"  {agent}: {status.get('status', 'unknown')}")

    elif cmd == "monitor":
        health_monitor_cycle()

    else:
        # Single health check
        agent_name = cmd if cmd in [
            "orchestrator", "watchdog_healer", "baku_analyst",
            "prompt_engineer", "screen_operator", "frontend_builder",
            "trilingual_editor", "visual_qa", "github_deployer",
            "faceless_director", "lead_prospector", "telegram_courier"
        ] else "orchestrator"
        check_agent_health(agent_name)
        print(json.dumps(AGENT_STATUSES.get(agent_name, {"status": "checked"}), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()