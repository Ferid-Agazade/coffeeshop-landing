#!/usr/bin/env python3
"""GitHub Deployer agent - handles site deployment to GitHub Pages.

Responsibilities:
- Deploy sites via python scripts/deploy_site.py
- GitHub authentication and push operations
- Clear tokens before push per CLAUDE.md
- Site optimization and publication
"""

import json
import sys
import os
import subprocess
from pathlib import Path

FREELLLMAPI = "http://127.0.0.1:4789/v1"
DEPLOY_SCRIPT = Path("scripts/deploy_site.py")

def clear_github_tokens():
    """Clear GITHUB_TOKEN and GH_TOKEN before git push per CLAUDE.md."""
    env_vars = ['GITHUB_TOKEN', 'GH_TOKEN']
    cleared = []

    for var in env_vars:
        if var in os.environ:
            del os.environ[var]
            cleared.append(var)
            print(f"[github_deployer] Cleared {var}")

    return cleared


def run_deploy_site(site_name):
    """Run the deploy_site.py script for a specific site."""
    try:
        script_path = Path("scripts/deploy_site.py")
        if script_path.exists():
            result = subprocess.run(
                [sys.executable, str(script_path), site_name],
                capture_output=True, text=True, timeout=120
            )
            print(f"[github_deployer] deploy_site.py output for {site_name}:")
            print(result.stdout)
            if result.stderr:
                print(f"[github_deployer] stderr: {result.stderr}")
            return result.returncode == 0
        else:
            print(f"[github_deployer] deploy_site.py not found at {script_path}")
            return False
    except Exception as e:
        print(f"[github_deployer] Error running deploy_site.py: {e}")
        return False


def gh_auth_setup():
    """Set up GitHub authentication."""
    try:
        result = subprocess.run(
            ["gh", "auth", "setup-git"],
            capture_output=True, text=True, timeout=30
        )
        print(f"[github_deployer] gh auth setup-git: {'success' if result.returncode == 0 else 'failed'}")
        if result.stdout:
            print(f"[github_deployer] stdout: {result.stdout[:200]}")
        if result.stderr:
            print(f"[github_deployer] stderr: {result.stderr[:200]}")
        return result.returncode == 0
    except Exception as e:
        print(f"[github_deployer] gh auth error: {e}")
        return False


def get_site_files(site_dir):
    """Get list of HTML files for a site."""
    path = Path(site_dir)
    if path.exists():
        return list(path.rglob("*.html"))
    return []


def validate_deployment_prep(directory):
    """Validate site is ready for deployment."""
    try:
        path = Path(directory)
        issues = []

        # Check for HTML files
        html_files = list(path.rglob("*.html"))
        if not html_files:
            issues.append(f"No HTML files found in {directory}")
        else:
            print(f"[github_deployer] Found {len(html_files)} HTML files in {directory}")

        # Check UTF-8 encoding
        for html_file in html_files[:3]:  # Check first 3
            try:
                with open(html_file, 'rb') as f:
                    content = f.read()
                content.decode('utf-8')
                print(f"[github_deployer] ✓ {html_file.name}: valid UTF-8")
            except UnicodeDecodeError:
                issues.append(f"{html_file.name}: UTF-8 decode error")

        # Check for Azerbaijani characters in sample
        azerbaijani_chars = ['Ə', 'ə', 'Ş', 'Ğ', 'İ', '₼']
        sample_file = html_files[0] if html_files else None
        if sample_file:
            try:
                with open(sample_file, 'rb') as f:
                    content = f.read().decode('utf-8', errors='replace')
                az_found = sum(1 for c in azerbaijani_chars if c in content)
                if az_found > 0:
                    print(f"[github_deployer] ✓ Azerbaijani chars in {sample_file.name}: {az_found}/{len(azerbaijani_chars)}")
                else:
                    issues.append(f"No Azerbaijani chars in {sample_file.name}")
            except Exception:
                pass

        return issues

    except Exception as e:
        print(f"[github_deployer] Error validating deployment prep: {e}")
        return [f"Validation error: {str(e)[:50]}"]


def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <deploy|validate|auth> [site_name]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "auth":
        gh_auth_setup()
    elif cmd == "validate":
        if len(sys.argv) < 3:
            print("Error: <directory> required")
            sys.exit(1)
        validate_deployment_prep(sys.argv[2])
    elif cmd == "deploy":
        if len(sys.argv) < 3:
            print("Error: <site_name> required")
            sys.exit(1)
        # Clear tokens first
        clear_github_tokens()
        # Run deployment
        success = run_deploy_site(sys.argv[2])
        if success:
            print(f"[github_deployer] ✓ {sys.argv[2]} deployed successfully")
        else:
            print(f"[github_deployer] ✗ {sys.argv[2]} deployment failed")
        sys.exit(0 if success else 1)
    else:
        print(f"[github_deployer] Unknown command: {cmd}")
        print("Available: auth, validate, deploy")


if __name__ == "__main__":
    main()