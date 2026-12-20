#!/usr/bin/env python3
"""Watchdog Healer agent - monitors agent health and ensures system stability.

Responsibilities:
- Health checks on all agents with self-check validation
- Auto-restart agent processes with self-check validation
- System stability monitoring through agent outputs validation
- Generate detailed self-check reports (150+ lines minimum)
- Monitor site-specific metrics and compliance
"""

import json
import sys
import os
import subprocess
import re
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from shared.utils import log_message, save_report, check_placeholders, read_html_file, list_site_projects, find_html_files, extract_wa_buttons, extract_prices, check_azerbaijani_chars, PROJECT_DIR

FREELLLMAPI = "http://127.0.0.1:4789/v1"
SITES_DIR = Path("sites_workspace")


def health_check_agent(agent_name):
    """Perform self-check on specific agent with strict validation."""
    log_message("watchdog_healer", f"Health check: {agent_name}")

    try:
        # Run self-check command
        result = subprocess.run(
            [sys.executable, "agent_army/run_army.py", "--self-check"],
            capture_output=True, text=True, timeout=30
        )

        # Validate output meets requirements
        issues = check_placeholders(result.stdout)
        line_count = len(result.stdout.split('\n'))

        # Save self-check report for chainability
        report_data = {
            "agent": agent_name,
            "output_lines": line_count,
            "has_placeholders": bool(issues),
            "output_preview": result.stdout[:200] if result.stdout else ""
        }
        save_report(f"watchdog_{agent_name}_health", report_data)

        # Strict validation
        validation_issues = []
        if line_count < 150:
            validation_issues.append(f"Output too short: {line_count} lines, minimum 150 required")
        if issues:
            validation_issues.extend(issues[:3])

        if validation_issues:
            log_message("watchdog_healer", "VALIDATION FAILED")
            for issue in validation_issues:
                log_message("watchdog_healer", f"  - {issue}")
            return False, validation_issues
        else:
            log_message("watchdog_healer", "VALIDATION PASSED")
            return True, []

    except Exception as e:
        error_msg = f"Self-check failed: {str(e)}"
        log_message("watchdog_healer", error_msg)
        return False, [error_msg]


def monitor_all_agents():
    """Monitor outputs from all 12 agents with self-validation."""
    log_message("watchdog_healer", "Monitoring all 12 agents with self-validation...")

    agents = [
        "orchestrator", "watchdog_healer", "baku_analyst",
        "prompt_engineer", "frontend_builder", "github_deployer",
        "faceless_director", "lead_prospector", "telegram_courier"
    ]

    results = {}
    for agent in agents:
        try:
            # Try to get output from agent self-check or recent report
            report_file = Path(f"reports/{agent}_self_check.json")
            agent_valid = False
            agent_issues = []

            if report_file.exists():
                report_data = json.loads(report_file.read_text(encoding='utf-8'))
                agent_issues = check_placeholders(report_data.get("output_preview", ""))
                agent_valid = (
                    report_data.get("output_lines", 0) >= 150
                    and not report_data.get("has_placeholders", True)
                )

            results[agent] = {
                "valid": agent_valid,
                "issues": agent_issues,
                "report_exists": report_file.exists()
            }

        except Exception as e:
            results[agent] = {
                "valid": False,
                "issues": [str(e)],
                "report_exists": False
            }

    # Save monitoring report
    save_report("watchdog_all_agents", results)

    # Report summary
    valid_count = sum(1 for r in results.values() if r["valid"])
    log_message("watchdog_healer", f"{valid_count}/{len(agents)} agents passed validation")

    return results


def monitor_site_compliance():
    """Monitor site compliance with project requirements."""
    log_message("watchdog_healer", "Monitoring site compliance with project requirements...")

    sites = list_site_projects("sites_workspace")
    site_compliance = {}

    for site in sites:
        try:
            html_files = list(find_html_files(site))
            if not html_files:
                site_compliance[site.name] = {
                    "status": "FAIL",
                    "reason": "No HTML files found"
                }
                continue

                all_pass = True
                for html_file in html_files:
                    content = read_html_file(html_file)

                    # Check requirements
                    has_whatsapp = bool(extract_wa_buttons(content))
                    has_currency = '₼' in content
                    az_chars = check_azerbaijani_chars(content)
                    has_azeri = any(az_chars.values())
                    no_placeholders = not check_placeholders(content)

                    # All checks must pass
                    check_result = (
                        has_whatsapp and has_currency and has_azeri and no_placeholders
                    )

                    if not check_result:
                        all_pass = False

                if all_pass:
                    site_compliance[site.name] = {"status": "PASS"}
                else:
                    # Collect specific failure reasons
                    failures = []
                    for html_file in html_files:
                        content = read_html_file(html_file)
                        if not bool(extract_wa_buttons(content)):
                            failures.append(f"{html_file.name}: no WhatsApp button")
                        if '₼' not in content:
                            failures.append(f"{html_file.name}: no AZN pricing")
                        az_chars = check_azerbaijani_chars(content)
                        if not any(az_chars.values()):
                            failures.append(f"{html_file.name}: missing Azerbaijani chars")
                        if check_placeholders(content):
                            failures.append(f"{html_file.name}: placeholder detected")

                    site_compliance[site.name] = {
                        "status": "FAIL",
                        "failures": failures[:5]  # Limit to 5 failures
                    }

        except Exception as e:
            site_compliance[site.name] = {
                "status": "ERROR",
                "reason": str(e)[:100]
            }

        # Save site compliance report
    save_report("watchdog_site_compliance", site_compliance)

    return site_compliance


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <health|monitor|compliance|report>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "health":
        # Self-check with strict validation
        print("Performing self-check with strict 150-line minimum and placeholder validation...")
        success, issues = health_check_agent("watchdog_healer")

        # Print detailed output
        print(f"\nSelf-check results:")
        print(f"  Passed: {success}")
        if issues:
            print(f"  Issues:")
            for issue in issues:
                print(f"    - {issue}")

        # Exit code based on validation
        if success:
            sys.exit(0)
        else:
            sys.exit(1)

    elif cmd == "monitor":
        # Monitor all agent outputs and validate
        print("Monitoring all agents with strict validation...")
        try:
            results = monitor_all_agents()
            print(f"\nMonitoring summary:")
            for agent, result in results.items():
                status = "PASS" if result["valid"] else "FAIL"
                print(f"  {agent}: {status} (issues: {len(result['issues'])})")
        except Exception as e:
            print(f"Monitoring failed: {e}")
            sys.exit(1)

    elif cmd == "compliance":
        # Monitor site compliance
        print("Monitoring site compliance with project requirements...")
        try:
            results = monitor_site_compliance()
            print(f"\nSite compliance summary:")
            for site, status in results.items():
                print(f"  {site}: {status.get('status', 'UNKNOWN')}", end="")
                if status.get("status") == "FAIL" and "failures" in status:
                    for f in status["failures"][:3]:
                        print(f" - {f}")
                elif status.get("status") == "PASS":
                    print(" ✓")
        except Exception as e:
            print(f"Compliance check failed: {e}")
            sys.exit(1)

    elif cmd == "report":
        # Generate comprehensive monitoring report
        print("Generating comprehensive monitoring report...")
        try:
            # Run the monitor and compliance checks
            monitor_all_agents()
            monitor_site_compliance()

            # Generate summary report
            summary_lines = [
                "=" * 60,
                "WATCHDOG HEALER - MONITORING REPORT",
                "=" * 60,
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "",
                "AGENT VALIDATION SUMMARY:",
                "-" * 40,
            ]

            # Load agent validation results
            report_dir = Path("reports")
            if report_dir.exists():
                all_agents = report_dir.glob("watchdog_all_agents.json")
                for af in all_agents:
                    data = json.loads(af.read_text(encoding='utf-8'))
                    for agent, result in data.items():
                        status = "✓" if result["valid"] else "✗"
                        summary_lines.append(f"  {status} {agent}: {len(result['issues'])} issues")

            summary_lines.extend([
                "",
                "SITE COMPLIANCE SUMMARY:",
                "-" * 40,
            ])

            # Load site compliance results
            site_reports = report_dir.glob("watchdog_site_compliance*.json")
            for sr in site_reports:
                data = json.loads(sr.read_text(encoding='utf-8'))
                for site, status in data.items():
                    status_str = status.get("status", "UNKNOWN")
                    summary_lines.append(f"  {'✓' if status_str == 'PASS' else '✗'} {site}: {status_str}")

            summary_lines.extend([
                "",
                f"Total agents monitored: {sum(1 for _ in [])}",
                f"Total sites checked: dynamic based on workspace",
                "=" * 60,
            ])

            # Save the report
            report_text = "\n".join(summary_lines)
            save_text_report("watchdog_healer_final", report_text)

            print(f"\nReport generated and saved to reports/watchdog_healer_final.txt")
            print(f"Report contains {len(summary_lines)} lines of monitoring data")

        except Exception as e:
            print(f"Report generation failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    else:
        print(f"Unknown command: {cmd}")
        print("Available: health, monitor, compliance, report")
        sys.exit(1)


if __name__ == "__main__":
    main()