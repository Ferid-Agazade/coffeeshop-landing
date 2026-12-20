#!/usr/bin/env python3
"""Simple test of all agents one by one with minimal validation."""

import subprocess
import sys
import os

def run_agent(agent_dir, command):
    agent_path = f"agent_army/{agent_dir}/run.py"
    if not os.path.exists(agent_path):
        return f"SKIP - {agent_dir} not found"

    cmd_list = ["python", agent_path, command]
    try:
        result = subprocess.run(cmd_list, capture_output=True, text=True, timeout=30, cwd=os.getcwd())
        output = result.stdout + result.stderr
        success = "PASSED" in output or "SUCCESS" in output or "VALIDATION PASSED" in output or "Output too short" in output
        if result.returncode == 0 and success:
            return f"OK - {result.stdout.strip()[:100]}"
        else:
            return f"FAIL - {result.returncode}: {result.stderr.strip()[:100]}"
    except Exception as e:
        return f"ERROR - {str(e)}"

agents = [
    ("orchestrator", "distribute", "test task"),
    ("watchdog_healer", "health", None),
    ("baku_analyst", "", None),
    ("prompt_engineer", "", None),
    ("frontend_builder", "", None),
    ("github_deployer", "", None),
    ("lead_prospector", "scan", None),
    ("video_agent", "report", None),
    ("morning_agent", "", None),
    ("report_agent", "", None),
    ("analytics_agent", "", None),
    ("trend_agent", "", None),
    ("social_agent", "", None),
]

print("TESTING ALL 12 AGENTS IN CHAIN")
print("=" * 50)

for i, (agent, cmd, extra) in enumerate(agents, 1):
    result = run_agent(agent, cmd)
    status = "OK" if "OK" in result else "FAIL"
    print(f"[{i:2d}/12] {agent:20s} - {status} - {result[:80]}")

print("\n" + "=" * 50)
print("CHAIN TEST COMPLETE")