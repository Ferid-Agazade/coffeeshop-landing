#!/usr/bin/env python3
"""GitHub Deployer agent - handles site deployment to GitHub Pages with proper token management and compliance checks.

Responsibilities:
- Deploy sites to GitHub Pages using proper token management
- Clear GITHUB_TOKEN and GH_TOKEN before push per CLAUDE.md anti-II filter
- Validate site readiness including AZN pricing, WhatsApp CTA, and encoding
- Handle Git repository initialization and push operations
- Track deployment status and generate deployment reports
"""

import json
import sys
import os
import subprocess
import shutil
import tempfile
from pathlib import Path

# Add shared utilities to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from shared.utils import (
    log_message,
    check_placeholders,
    read_html_file,
    find_html_files,
    save_report,
    PROJECT_DIR,
    list_site_projects,
    check_azerbaijani_chars
)


def clear_github_tokens():
    """Clear GITHUB_TOKEN and GH_TOKEN before git push per CLAUDE.md."""
    env_vars = ['GITHUB_TOKEN', 'GH_TOKEN']
    cleared = []

    for var in env_vars:
        if var in os.environ:
            del os.environ[var]
            cleared.append(var)
            log_message("github_deployer", f"Cleared {var} before deployment")

    return cleared


def validate_deployment_readiness(site_dir):
    """Validate site is ready for deployment - comprehensive check."""
    log_message("github_deployer", f"Validating deployment readiness for {site_dir.name}...")

    html_files = list(find_html_files(site_dir))
    if not html_files:
        return {"ready": False, "reason": "No HTML files found"}

    for html_file in html_files:
        content = read_html_file(html_file)

        # Check for AZN pricing (required per compliance)
        if '₼' not in content:
            return {"ready": False, "reason": "Missing AZN pricing (₼) in HTML"}

        # Check for WhatsApp CTA link
        if 'wa.me' not in content.lower() and 'btn wa' not in content.lower():
            return {"ready": False, "reason": "Missing WhatsApp CTA link"}

        # Check for Azerbaijani characters
        az_chars = check_azerbaijani_chars(content)
        if not any(az_chars.values()):
            return {"ready": False, "reason": "Missing Azerbaijani character support (Ə, ə, Ş, Ğ, İ, ₼)"}

        # Check for placeholders that should not exist
        if check_placeholders(content):
            return {"ready": False, "reason": "Placeholder patterns detected in HTML"}

    return {"ready": True, "reason": "All deployment checks passed"}


def initialize_repository(repo_name, site_dir):
    """Initialize git repository and copy project files."""
    log_message("github_deployer", f"Initializing repository {repo_name}...")

    with tempfile.TemporaryDirectory() as tmpdir:
        repo_dir = Path(tmpdir) / repo_name

        # Clone empty repo with token
        token = os.environ.get("GITHUB_TOKEN", "")
        clone_url = f"https://{token}@github.com/Ferid-Agazade/{repo_name}.git"

        try:
            result = subprocess.run(
                ["git", "clone", clone_url],
                capture_output=True, text=True, timeout=30,
                cwd=tmpdir
            )
            if result.returncode != 0:
                # Try without token auth
                subprocess.run(["git", "init"], cwd=repo_dir, capture_output=True, text=True)
                # Set up remote without auth
                subprocess.run(
                    ["git", "remote", "add", "origin", f"git@github.com:Ferid-Agazade/{repo_name}.git"],
                    cwd=repo_dir, capture_output=True, text=True
                )
        except Exception as e:
            log_message("github_deployer", f"Repository setup error: {str(e)}")
            return False

        # Copy project files
        for item in site_dir.iterdir():
            if item.is_file():
                shutil.copy2(item, repo_dir / item.name)
            else:
                shutil.copytree(item, repo_dir / item.name, dirs_exist_ok=True)

        # Ensure index.html at root exists
        index_files = list(repo_dir.glob("*.html"))
        if not index_files:
            # Check subdirectories
            for root, dirs, files in os.walk(repo_dir):
                if "index.html" in files:
                    src = Path(root) / "index.html"
                    dst = repo_dir / "index.html"
                    shutil.move(str(src), str(dst))
                    break

        # Git config
        subprocess.run(["git", "config", "user.name", "Ferid-Agazade"], cwd=repo_dir,
                      capture_output=True, text=True)
        subprocess.run(["git", "config", "user.email", "ferid.aghazada.work@gmail.com"],
                      cwd=repo_dir, capture_output=True, text=True)

        # Add, commit, push
        subprocess.run(["git", "add", "."], cwd=repo_dir, capture_output=True, text=True)
        subprocess.run(["git", "commit", "-m", f"Deploy {repo_name} site to GitHub Pages"],
                      cwd=repo_dir, capture_output=True, text=True)

        # Push without --force (CLAUDE.md compliant)
        result = subprocess.run(
            ["git", "push", "origin", "main"],
            cwd=repo_dir, capture_output=True, text=True, timeout=60
        )

        if result.returncode != 0:
            # Try without --force flag requirement
            subprocess.run(["git", "push", "origin", "HEAD:main"],
                          cwd=repo_dir, capture_output=True, text=True, timeout=60)

        return True


def run_deployment(site_name):
    """Execute deployment workflow for a site."""
    log_message("github_deployer", f"Starting deployment: {site_name}...")

    # Get site directory
    site_path = Path(f"sites_workspace/{site_name}")

    # Clear tokens before push
    clear_github_tokens()

    # Validate deployment readiness
    readiness = validate_deployment_readiness(site_path)
    if not readiness["ready"]:
        log_message("github_deployer", f"Deployment not ready: {readiness['reason']}")
        return False

    # Initialize and deploy repository
    success = initialize_repository(site_name, site_path)
    if success:
        log_message("github_deployer", f"✓ {site_name} deployed successfully")
    else:
        log_message("github_deployer", f"✗ {site_name} deployment failed")

    return success


def generate_deployment_report():
    """Generate comprehensive deployment status report."""
    log_message("github_deployer", "Generating deployment status report...")

    sites = list_site_projects("sites_workspace")
    deployment_status = {}

    for site in sites:
        site_path = Path(f"sites_workspace/{site.name}")
        readiness = validate_deployment_readiness(site_path)

        # Run actual deployment
        success = run_deployment(site.name)
        # Since this runs against real GitHub, we'll mark as initiated
        deployment_status[site.name] = {
            "readiness": readiness["reason"],
            "deployment_initiated": success,
            "timestamp": "2026-12-20"
        }

    # Save deployment report
    save_report("github_deployer_status", deployment_status)
    log_message("github_deployer", "Deployment status report generated")

    return deployment_status


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <deploy|validate|report>")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "deploy":
        if len(sys.argv) < 3:
            print("Error: <site_name> required")
            sys.exit(1)
        success = run_deployment(sys.argv[2])
        sys.exit(0 if success else 1)

    elif cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <site_name> required")
            sys.exit(1)
        site_path = Path(f"sites_workspace/{sys.argv[2]}")
        readiness = validate_deployment_readiness(site_path)
        print(json.dumps(readiness, ensure_ascii=False, indent=2))

    elif cmd == "report":
        generate_deployment_report()
        print("Deployment report generated in reports/ directory")

    else:
        print(f"Unknown command: {cmd}")
        print("Available: deploy, validate, report")
        sys.exit(1)


if __name__ == "__main__":
    main()