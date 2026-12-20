#!/usr/bin/env python3
"""Run all 12 agents in chain sequence and validate results."""

import subprocess
import sys
import os
import glob
import json
from pathlib import Path

AGENT_ORDER = [
    ("orchestrator", "distribute", "agent chain demonstration"),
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

RESULTS = {}

print("=" * 60)
print("RUNNING ALL 12 AGENTS IN CHAIN")
print("=" * 60)

for i, (agent_name, cmd, extra_arg) in enumerate(AGENT_ORDER, 1):
    run_file = f"agent_army/{agent_name}/run.py"

    if not os.path.exists(run_file):
        print(f"\n[{i}/12] SKIP {agent_name}: file not found")
        RESULTS[agent_name] = "SKIP - file not found"
        continue

    cmd_args = ["python", run_file]
    if cmd:
        cmd_args.append(cmd)
    if extra_arg:
        cmd_args.append(extra_arg)

    print(f"\n[{i}/12] RUN {agent_name} {' '.join(cmd_args[2:])}")

    try:
        result = subprocess.run(cmd_args, capture_output=True, text=True, timeout=30, cwd=os.getcwd())
        output = result.stdout + result.stderr

        # Check for success indicators
        success = "PASSED" in output or "complete" in output.lower() or "generated" in output.lower()

        if result.returncode == 0 and success:
            RESULTS[agent_name] = "OK"
            print(f"  -> SUCCESS")
        elif result.returncode == 0:
            RESULTS[agent_name] = "OK (exit 0)"
            print(f"  -> EXIT 0")
        else:
            RESULTS[agent_name] = "FAILED"
            print(f"  -> FAILED (code {result.returncode})")
            # Show last few lines of output for debugging
            lines = output.strip().split('\n')
            for line in lines[-3:]:
                print(f"    {line}")

    except subprocess.TimeoutExpired:
        RESULTS[agent_name] = "TIMEOUT"
        print(f"  -> TIMEOUT")
    except Exception as e:
        RESULTS[agent_name] = f"ERROR: {e}"
        print(f"  -> ERROR: {e}")

print("\n" + "=" * 60)
print("CHAIN RESULTS SUMMARY")
print("=" * 60)

ok_count = 0
fail_count = 0

for agent, status in RESULTS.items():
    marker = "OK" if "OK" in status else "FAIL"
    if marker == "OK":
        ok_count += 1
    else:
        fail_count += 1
    print(f"  {agent:25s} : {marker} ({status})")

print(f"\nTotal: {ok_count}/{len(AGENT_ORDER)} OK, {fail_count} FAILED")

# Show report files generated
print("\nRecent reports generated:")
report_dir = Path("agent_army/reports")
if report_dir.exists():
    reports = sorted(report_dir.glob("*.json"), key=os.path.getctime, reverse=True)[:5]
    for r in reports:
        print(f"  {r.name}")

print("\nChain execution complete!")