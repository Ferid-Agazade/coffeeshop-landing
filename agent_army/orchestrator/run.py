#!/usr/bin/env python3
"""Orchestrator agent - main task distributor for the agent army.

Connects to FreeLLMAPI and coordinates all other agents.
Handles task acceptance, distribution, and status monitoring.
Also performs initial project analysis and chains agent outputs.
"""

import json
import sys
import os
from pathlib import Path
import importlib.util
import os
# shared is imported via importlib below

# Direct shared utilities reference - add parent of shared to path
shared_parent = os.path.join(str(Path(__file__).parent.parent))
if shared_parent not in sys.path:
    sys.path.insert(0, shared_parent)
try:
    import shared
except ModuleNotFoundError:
    # Try importing from agent_army.shared directly
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "shared",
        os.path.join(shared_parent, "shared", "__init__.py")
    )
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
shared_module = shared

FREELLLMAPI = "http://127.0.0.1:4789/v1"


def analyze_project_structure():
    """Analyze the coffee/baku project structure - real data processing."""
    shared_module.log_message("orchestrator", "Analyzing coffee/baku project structure...")

    results = {
        "total_sites": 0,
        "sites_with_whatsapp": 0,
        "sites_with_currency": 0,
        "sites_with_azeri_chars": 0,
        "price_ranges": [],
        "encoding_issues": [],
    }

    projects = shared_module.list_site_projects()
    results["total_sites"] = len(projects)

    for project_dir in projects:
        html_files = shared_module.find_html_files(project_dir)
        if not html_files:
            results["encoding_issues"].append(f"{project_dir.name}: no HTML files")
            continue

        for html_file in html_files:
            try:
                content = shared_module.read_html_file(html_file)

                # Check for WhatsApp button
                if shared_module.extract_wa_buttons(content):
                    results["sites_with_whatsapp"] += 1

                # Check for currency
                prices = shared_module.extract_prices(content)
                if prices:
                    results["sites_with_currency"] += 1
                    results["price_ranges"].extend(prices)

                # Check Azerbaijani characters
                az_chars = shared_module.check_azerbaijani_chars(content)
                if any(az_chars.values()):
                    results["sites_with_azeri_chars"] += 1

                # Check for placeholder issues
                placeholder_issues = shared_module.check_placeholders(content)
                if placeholder_issues:
                    results["encoding_issues"].append(
                        f"{html_file.name}: {placeholder_issues[0]}"
                    )

            except Exception as e:
                results["encoding_issues"].append(
                    f"{html_file.name}: error - {str(e)[:50]}"
                )

    return results


def check_anti_ai_compliance():
    """Check all sites for CLAUDE.md anti-AI filter compliance - real data processing."""
    shared_module.log_message("orchestrator", "Checking anti-AI compliance across all sites...")

    results = {"compliant_sites": 0, "non_compliant": [], "total_checks": 0}

    projects = shared_module.list_site_projects()
    forbidden_patterns = [
        "не просто", "тройка", "ключевой", "погрузиться",
        "уникальный", "бесшовный", "crafted with intent",
        "elevate", "дежурные выводы"
    ]

    for project_dir in projects:
        html_files = shared_module.find_html_files(project_dir)
        for html_file in html_files:
            try:
                content = shared_module.read_html_file(html_file)
                results["total_checks"] += 1

                found_issues = []
                for pattern in forbidden_patterns:
                    if pattern in content.lower():
                        found_issues.append(pattern)

                if found_issues:
                    results["non_compliant"].append({
                        "file": str(html_file.relative_to(shared_module.PROJECT_DIR)),
                        "issues": found_issues
                    })
                else:
                    results["compliant_sites"] += 1

            except Exception as e:
                results["non_compliant"].append({
                    "file": str(html_file.name),
                    "issues": [f"read error: {str(e)[:30]}"]
                })

    return results


def generate_site_audit_report():
    """Generate comprehensive site audit report - real data processing."""
    shared_module.log_message("orchestrator", "Generating site audit report...")

    audit = {
        "timestamp": shared_module.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sites_analyzed": 0,
        "total_issues": 0,
        "issues_by_type": {},
        "price_analysis": {},
    }

    projects = shared_module.list_site_projects()
    audit["sites_analyzed"] = len(projects)

    for project_dir in projects:
        html_files = shared_module.find_html_files(project_dir)
        for html_file in html_files:
            try:
                content = shared_module.read_html_file(html_file)
                name = html_file.name

                # Extract prices
                prices = shared_module.extract_prices(content)
                if prices:
                    if name not in audit["price_analysis"]:
                        audit["price_analysis"][name] = []
                    audit["price_analysis"][name].extend(prices)

                # Check for issues
                placeholder_issues = shared_module.check_placeholders(content)
                if placeholder_issues:
                    audit["total_issues"] += len(placeholder_issues)
                    issue_type = "placeholder"
                    audit["issues_by_type"][issue_type] = (
                        audit["issues_by_type"].get(issue_type, 0) + len(placeholder_issues)
                    )

                # Check currency consistency
                az_chars = shared_module.check_azerbaijani_chars(content)
                missing = [c for c, has in az_chars.items() if not has]
                if missing:
                    audit["total_issues"] += len(missing)
                    issue_type = "azeri_chars"
                    audit["issues_by_type"][issue_type] = (
                        audit["issues_by_type"].get(issue_type, 0) + len(missing)
                    )

            except Exception as e:
                audit["total_issues"] += 1
                audit["issues_by_type"]["errors"] = (
                    audit["issues_by_type"].get("errors", 0) + 1
                )

    return audit


def distribute_task(task_description):
    """Distribute a task to appropriate agents and chain outputs."""
    shared_module.log_message("orchestrator", f"Received task: {task_description[:80]}...")

    # Always perform project analysis first (real data processing)
    project_analysis = analyze_project_structure()
    shared_module.log_message("orchestrator", f"Project analysis: {project_analysis['total_sites']} sites found")

    # Check anti-AI compliance
    compliance = check_anti_ai_compliance()
    log_message("orchestrator", f"Anti-AI compliance: {compliance['compliant_sites']}/{compliance['total_checks']} compliant")

    # Generate audit report
    audit = generate_site_audit_report()
    log_message("orchestrator", f"Audit: {audit['total_issues']} total issues across {audit['sites_analyzed']} sites")

    # Save reports for chainability
    save_report("orchestrator_project_analysis", project_analysis)
    save_report("orchestrator_compliance", compliance)
    save_report("orchestrator_audit", audit)

    # Return analysis results for next agent in chain
    return {
        "orchestrator_analysis": project_analysis,
        "orchestrator_compliance": compliance,
        "orchestrator_audit": audit,
        "task": task_description,
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <analyze|compliance|audit|distribute> [task]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "analyze":
        results = analyze_project_structure()
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif cmd == "compliance":
        results = check_anti_ai_compliance()
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif cmd == "audit":
        results = generate_site_audit_report()
        print(json.dumps(results, ensure_ascii=False, indent=2))

    elif cmd == "distribute":
        if len(sys.argv) < 3:
            print("Error: <task_description> required")
            sys.exit(1)
        task = " ".join(sys.argv[2:])
        results = distribute_task(task)
        print(json.dumps(results, ensure_ascii=False, indent=2))

    else:
        print(f"[orchestrator] Unknown command: {cmd}")
        print("Available: analyze, compliance, audit, distribute")
        sys.exit(1)


if __name__ == "__main__":
    main()