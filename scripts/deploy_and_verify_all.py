#!/usr/bin/env python3
"""
Deploy and verify all 6 coffeeshop landing sites on GitHub Pages.
Checks HTTP statuses, deploys missing/stale sites, and outputs final status.
"""

import os
import sys
import json
import time
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Dict, Any
import urllib.request
import urllib.error


# Configuration from .env
GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "ferid-aghazada")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
SITES_WORKSPACE = Path("C:/Users/Fuad/Desktop/Coffeeshop landing/sites_workspace")


# Site mapping: slug -> (display_name, sites_workspace_subfolder)
SITES = {
    "ember-bloom-baku": ("ember-bloom-baku", "ember-bloom-original"),
    "dental-baku": ("dental-baku", "dental-baku"),
    "detailing-baku": ("detailing-baku", "detailing-baku"),
    "barbershop-baku": ("barbershop-baku", "barbershop-baku"),
    "pilates-baku": ("pilates-baku", "pilates-baku"),
    "agency-baku": ("agency-baku", "agency-baku"),
}


def check_http_status(url: str) -> int:
    """Check HTTP status code for a URL."""
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status
    except Exception as e:
        print(f"  Error checking {url}: {e}")
        return 0


def github_api_request(method: str, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
    """Make a GitHub API request with authentication."""
    if not GITHUB_TOKEN:
        print("  ERROR: GITHUB_TOKEN not set")
        return None

    url = f"https://api.github.com{endpoint}"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Coffeeshop-Deploy-Script"
    }

    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8") if data else None,
                                  headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"  GitHub API error {e.code}: {e.read().decode('utf-8')[:200]}")
        return None
    except Exception as e:
        print(f"  GitHub API error: {e}")
        return None


def repo_exists(repo_name: str) -> bool:
    """Check if a GitHub repository exists."""
    result = github_api_request("GET", f"/repos/{GITHUB_USERNAME}/{repo_name}")
    return result is not None


def create_repo(repo_name: str, description: str = "") -> bool:
    """Create a GitHub repository."""
    print(f"  Creating repo: {repo_name}")
    result = github_api_request("POST", "/user/repos", {
        "name": repo_name,
        "description": description,
        "auto_init": False,
        "has_issues": False,
        "has_projects": False,
        "has_wiki": False,
        "private": False
    })
    return result is not None


def enable_github_pages(repo_name: str, branch: str = "main", path: str = "/") -> bool:
    """Enable GitHub Pages for a repository."""
    result = github_api_request("POST", f"/repos/{GITHUB_USERNAME}/{repo_name}/pages", {
        "source": {"branch": branch, "path": path}
    })
    return result is not None


def deploy_site(project_name: str, repo_name: str) -> bool:
    """Deploy a site from sites_workspace to GitHub Pages repository."""
    project_path = SITES_WORKSPACE / project_name
    if not project_path.exists():
        print(f"  ERROR: Project not found: {project_path}")
        return False

    if not any(project_path.iterdir()):
        print(f"  ERROR: Project directory is empty: {project_path}")
        return False

    # Use repo_name as-is (already slug-formatted)
    target_repo = repo_name

    # Create repository if it doesn't exist
    if not repo_exists(target_repo):
        if not create_repo(target_repo, f"Coffeeshop landing - {project_name}"):
            print(f"  Failed to create repository {target_repo}")
            return False
        print(f"  Repository created")
    else:
        print(f"  Repository already exists")

    # Prepare temp directory for git operations
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_dir = Path(tmpdir) / target_repo

        # Clone the empty repo (or existing)
        clone_url = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_USERNAME}/{target_repo}.git"
        try:
            result = subprocess.run(
                ["git", "clone", clone_url],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode != 0:
                print(f"  Git clone failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"  Git clone exception: {e}")
            return False

        # Copy project files
        try:
            for item in project_path.iterdir():
                if item.is_file():
                    shutil.copy2(item, repo_dir / item.name)
                else:
                    shutil.copytree(item, repo_dir / item.name, dirs_exist_ok=True)
        except Exception as e:
            print(f"  Error copying files: {e}")
            return False

        # Ensure index.html exists at root
        index_files = list(repo_dir.glob("*.html"))
        if not index_files:
            print(f"  WARNING: No index.html found in {project_name}, checking subdirs...")
            # Try to find index.html
            for root, dirs, files in os.walk(repo_dir):
                if "index.html" in files:
                    # Move it to root
                    src = Path(root) / "index.html"
                    dst = repo_dir / "index.html"
                    shutil.move(str(src), str(dst))
                    break

        if not (repo_dir / "index.html").exists():
            print(f"  ERROR: No index.html found in {project_name} after search")
            return False

        # Git config
        try:
            subprocess.run(["git", "config", "user.name", GITHUB_USERNAME], cwd=repo_dir,
                          capture_output=True, text=True)
            subprocess.run(["git", "config", "user.email", f"{GITHUB_USERNAME}@users.noreply.github.com"],
                          cwd=repo_dir, capture_output=True, text=True)
        except Exception as e:
            print(f"  Git config error: {e}")
            return False

        # Add, commit, push
        try:
            subprocess.run(["git", "add", "."], cwd=repo_dir, capture_output=True, text=True, timeout=30)
            subprocess.run(["git", "commit", "-m", f"Deploy {project_name} to GitHub Pages"],
                          cwd=repo_dir, capture_output=True, text=True, timeout=30)
            result = subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=repo_dir, capture_output=True, text=True, timeout=60
            )
            if result.returncode != 0:
                # Try pushing to gh-pages if main fails
                result2 = subprocess.run(
                    ["git", "push", "origin", "gh-pages"],
                    cwd=repo_dir, capture_output=True, text=True, timeout=60
                )
                if result2.returncode != 0:
                    print(f"  Git push failed: {result.stderr} {result2.stderr}")
                    return False
        except Exception as e:
            print(f"  Git operations error: {e}")
            return False

        print(f"  Files pushed to {target_repo}")

    # Enable GitHub Pages
    try:
        if not enable_github_pages(target_repo):
            print(f"  WARNING: GitHub Pages enable may already be active")
    except Exception as e:
        print(f"  WARNING: Pages enable error (may already be enabled): {e}")

    return True


def main():
    """Main function: check statuses, deploy as needed, verify, and output final status."""
    print("=" * 60)
    print("Coffeeshop Landing - Deploy and Verify All 6 Sites")
    print("=" * 60)
    print()

    # Check GitHub token
    if not GITHUB_TOKEN:
        print("ERROR: GITHUB_TOKEN environment variable not set!")
        print("Copy from .env and set it, or pass directly.")
        sys.exit(1)

    print(f"GitHub username: {GITHUB_USERNAME}")
    print(f"Sites workspace: {SITES_WORKSPACE}")
    print()

    results = {}

    # Phase 1: Check HTTP statuses of all live sites
    print("PHASE 1: Checking HTTP statuses of live sites...")
    print()
    live_statuses = {}
    for slug, (display_name, ws_dir) in SITES.items():
        url = f"https://ferid-agazade.github.io/{slug}/"
        status = check_http_status(url)
        live_statuses[slug] = status
        print(f"  {display_name}: {url} -> {status}")
    print()

    # Phase 2: Deploy sites that aren't 200 or have stale content
    print("PHASE 2: Deploying sites that need updates...")
    print()

    for slug, (display_name, ws_dir) in SITES.items():
        url = f"https://ferid-agazade.github.io/{slug}/"
        status = live_statuses[slug]

        if status == 200:
            print(f"  {display_name}: Already 200 (status OK), skipping deployment...")
            results[slug] = {"status": 200, "url": url, "deployed": False}
            continue

        print(f"  {display_name}: Status = {status}, needs deployment...")
        success = deploy_site(project_name=ws_dir, repo_name=slug)
        results[slug] = {"status": 200 if success else 0, "url": url, "deployed": success}

        # Small delay between deployments
        time.sleep(2)

    # Phase 3: Wait 15 seconds then re-verify
    print("PHASE 3: Waiting 15 seconds before final verification...")
    print("  Countdown: 15...")
    for i in range(15, 0, -1):
        print(f"  {i}...")
        time.sleep(1)

    # Phase 4: Final verification
    print()
    print("PHASE 4: Final verification after 15-second delay...")
    print()
    final_statuses = {}
    for slug, (display_name, ws_dir) in SITES.items():
        url = f"https://ferid-agazade.github.io/{slug}//"
        status = check_http_status(url)
        final_statuses[slug] = status
        print(f"  {display_name}: {url} -> {status}")
        results[slug]["final_status"] = status

    # Phase 5: Output final short list
    print()
    print("=" * 60)
    print("FINAL STATUS - 6 SITES WITH HTTP STATUSES")
    print("=" * 60)
    print()
    for slug in ["ember-bloom-baku", "dental-baku", "detailing-baku", "barbershop-baku", "pilates-baku", "agency-baku"]:
        r = results[slug]
        print(f"  https://ferid-agazade.github.io/{slug}/ -> {r['final_status']}")

    print()
    print("Deployment complete.")


if __name__ == "__main__":
    main()