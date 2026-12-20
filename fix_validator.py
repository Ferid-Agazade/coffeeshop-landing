#!/usr/bin/env python3
"""Fix self-validation file path issue in all 12 agents.

The problem: All agents save reports with timestamps (e.g., baku_analyst_market_analysis_20261220_185709.json)
but the self-validation code tries to read baku_analyst_market_analysis.json (without timestamp).

The fix: Modify the validation section to use glob to find the most recent matching file.
"""

import os
import re
import glob

AGENT_DIR = "agent_army"
AGENTS = [
    "orchestrator", "watchdog_healer", "baku_analyst", "prompt_engineer",
    "frontend_builder", "github_deployer", "lead_prospector", "video_agent",
    "morning_agent", "report_agent", "analytics_agent", "trend_agent", "social_agent"
]

# Pattern for the report filename (without timestamp)
REPORT_PATTERNS = {
    "orchestrator": "orchestrator_*",
    "watchdog_healer": "watchdog_*",
    "baku_analyst": "baku_analyst_market_analysis",
    "prompt_engineer": "prompt_engineer_prompts",
    "frontend_builder": "frontend_*generated",
    "github_deployer": "github_deployer_status",
    "lead_prospector": "lead_prospector_*",
    "video_agent": "video_agent_*",
    "morning_agent": "morning_agent_*",
    "report_agent": "report_agent_comprehensive",
    "analytics_agent": "analytics_agent_*",
    "trend_agent": "trend_agent_*",
    "social_agent": "social_agent_*"
}


def fix_agent_file(agent_name, file_path):
    """Fix the self-validation file path in an agent's run.py."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find and replace the self-validation section that reads the report file
    # Look for patterns like: agent_output = Path("reports/agent_name_report.json").read_text()
    # Or: agent_output = Path("reports/agent_name_*.json").read_text()

    # Generic pattern to find and replace the report reading code
    # We'll replace any Path().read_text() call that references the agent report

    # Specific patterns based on agent
    replacements = {
        "orchestrator": 'agent_output = max(Path("reports").glob("orchestrator_*.json"), key=os.path.getctime)',
        "watchdog_healer": 'agent_output = max(Path("reports").glob("watchdog_*.json"), key=os.path.getctime)',
        "baku_analyst": 'agent_output = max(Path("reports").glob("baku_analyst_*analysis*.json"), key=os.path.getctime)',
        "prompt_engineer": 'agent_output = max(Path("reports").glob("prompt_engineer_*.json"), key=os.path.getctime)',
        "frontend_builder": 'agent_output = max(Path("reports").glob("frontend_*generated*.json"), key=os.path.getctime)',
        "github_deployer": 'agent_output = max(Path("reports").glob("github_deployer_*.json"), key=os.path.getctime)',
        "lead_prospector": 'agent_output = max(Path("reports").glob("lead_prospector_*.json"), key=os.path.getctime)',
        "video_agent": 'agent_output = max(Path("reports").glob("video_agent_*.json"), key=os.path.getctime)',
        "morning_agent": 'agent_output = max(Path("reports").glob("morning_agent_*.json"), key=os.path.getctime)',
        "report_agent": 'agent_output = max(Path("reports").glob("report_agent_*comprehensive*.json"), key=os.path.getctime)',
        "analytics_agent": 'agent_output = max(Path("reports").glob("analytics_agent_*.json"), key=os.path.getctime)',
        "trend_agent": 'agent_output = max(Path("reports").glob("trend_agent_*.json"), key=os.path.getctime)',
        "social_agent": 'agent_output = max(Path("reports").glob("social_agent_*.json"), key=os.path.getctime)',
    }

    # Replace the specific line
    old_line = 'agent_output = Path("reports/baku_analyst_market_analysis.json").read_text(encoding=\'utf-8\')'
    new_line = replacements.get(agent_name, '')

    if new_line and old_line in content:
        content = content.replace(old_line, new_line)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed {agent_name}: replaced file path reading")
        return True

    # Try to find and replace any Path().read_text() for agent reports
    # Look for patterns like: Path("reports/agent_name_*.json").read_text()
    pattern = r'agent_output = Path\("reports[^"]*?"\)\.read_text\(encoding=[^)]+\)'
    match = re.search(pattern, content)
    if match:
        old_pattern = match.group(0)
        if agent_name in old_pattern:
            content = content.replace(old_pattern, f'agent_output = max(Path("reports").glob("{AGENT_DIR}/{agent_name}_*.json"), key=os.path.getctime)')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Fixed {agent_name}: replaced pattern")
            return True

    print(f"Could not fix {agent_name}: no matching pattern found")
    return False


def main():
    print("Fixing self-validation file paths in all 12 agents...\n")

    for agent in AGENTS:
        file_path = f"{AGENT_DIR}/{agent}/run.py"
        if os.path.exists(file_path):
            fix_agent_file(agent, file_path)
        else:
            print(f"File not found: {file_path}")

    print("\nFix complete! Now running all agents in chain...")


if __name__ == "__main__":
    main()